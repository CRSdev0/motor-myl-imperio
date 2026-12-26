"""Proyecciones explícitas para elecciones de laboratorio, no son reglas de juego."""
from myl.engine.actions import ActionType as A
from myl.engine.vista_jugador import texto_impreso_efectivo
from myl.engine.cards import Zone as Z
from myl.engine.marcos import MarcoHabilidad
from .perfil_sombra import impresion

_PUBLICAS=frozenset((Z.RESERVA_ORO,Z.ORO_PAGADO,Z.LINEA_DEFENSA,Z.LINEA_ATAQUE,
                     Z.LINEA_APOYO,Z.CEMENTERIO,Z.DESTIERRO))
_DESTINOS={"mano":"Mano","cementerio":"Cementerio","destierro":"Destierro",
           "oro_pagado":"Oro Pagado","reserva_oro":"Reserva de Oro", "reserva":"Reserva de Oro","jugar":"Jugar"}
# Solo claves con significado identificado. Nunca el prompt ni los parámetros del Game.
_SELECCIONES={"descartar":"descartar","destruir":"destruir","desterrar":"desterrar",
              "barajar":"barajar","subir":"subir_a_mano"}
_EVENTOS_DISPARO={"etb_dispara":"entrada_en_juego", "ataque_dispara":"ataque",
                  "bloqueo_dispara":"bloqueo", "dano_castillo_dispara":"daño_al_Castillo",
                  "dano_combate_dispara":"daño_de_combate",
                  "salida_dispara":"salida_del_juego", "movida_dispara":"cambio_de_zona",
                  "salida_aliado_dispara":"aliado_al_destierro",
                  "afectado_dispara":"afectado", "fase_final_dispara":"fase_final",
                  "robo_dispara":"robo","mano_por_oro_dispara":"entrada_mano_por_oro"}

def _pendiente_cartas(g,j):
    if not g.elecciones: return None
    p=g.elecciones[0]
    return p if p.jugador==j and p.tipo.value=="cartas" else None

def adivina_mostradas(g,j,v,acciones):
    """Solo candidatas del efecto exacto, ya publicadas; no relee el Castillo."""
    p=_pendiente_cartas(g,j)
    if (p is None or p.privada or p.jugador_programa!=j or p.candidatos_etiquetas
            or p.clave!=f"jugar_mostradas:{j}" or p.parametro!="carta_jugar"
            or p.mostradas_lab!="adivina_szgany" or p.minimo!=1 or p.maximo!=1
            or p.eleccion_uids):
        return None
    ev=next((e for e in reversed(g.eventos_publicos())
             if e.get("tipo")=="mostrar_resuelto" and e.get("motivo")=="adivina_szgany"
             and e.get("jugador")==j and e.get("castillo")==j and e.get("turno")==g.state.turno),None)
    cand=set(p.candidatos)
    if (ev is None or len(cand)!=len(p.candidatos) or not 1<=len(cand)<=2
            or not cand<=set(ev.get("reveladas",()))):
        return None
    info={}
    for u in cand:
        c=g._buscar_instancia(u)
        if (c is None or c.zona is not Z.CASTILLO or c.owner!=j or c.def_id<0
                or not any(x is c for x in g.state.jugadores[j].castillo)):
            return None
        d=g.db.get(c.def_id)
        ed=g.db.ediciones.get(d.edicion_id) or {}
        info[u]={"nombre":d.nombre,"edicion":ed.get("slug"),"numero":d.numero,
                 "tipo":d.tipo.value,"coste_impreso":d.coste_oro}
    orden=sorted(info,key=lambda u:(info[u]["nombre"].casefold(),str(info[u]["numero"]),u))
    refs={u:f"m{i+1}" for i,u in enumerate(orden)}
    opciones=[]
    for a in acciones:
        if a.tipo is not A.ELEGIR_CARTAS or len(a.uids)!=1 or a.uids[0] not in refs:
            return None
        opciones.append((a,{"tipo":"elegir_carta_mostrada","agregar":refs[a.uids[0]]}))
    if not opciones or len(opciones)!=len(cand):
        return None
    opciones.sort(key=lambda t:t[1]["agregar"])
    ctx={"tipo":"adivina_totems_ya_mostrados","candidatas":[{"ref":refs[u],**info[u]} for u in orden],
         "minimo":1,"maximo":1,"seleccionadas":[],"destino_indicado":"Jugar",
         "pago":{"reduccion_oro":1,"minimo_oro":1}}
    return ctx,opciones,refs


def _titular_castillo(g,j,p):
    if p is None or not p.privada or p.jugador_programa!=j or p.candidatos_etiquetas:
        return None
    propia=g.state.jugadores[j].castillo
    if (getattr(p,"calfucura_2062_lab",False) is True and p.clave==f"buscar:{j}:castillo_y_cementerio_propio"
            and p.dueno_castillo==j and p.destino=="mano" and p.barajar_castillo_despues
            and p.revelar_busqueda_filtrada and len(p.origenes)==1 and p.minimo==1 and p.maximo==p.n==2
            and len(p.eleccion_uids)==1):
        return "buscar_mezcla_calfucura"
    # #2062: Castillo y Cementerio propios juntos, exacta forma de pendiente.
    cem=g.state.jugadores[j].cementerio
    if (p.clave==f"buscar_mezcla:{j}" and p.dueno_castillo==j and p.destino=="mano"
            and p.barajar_castillo_despues and p.revelar_busqueda_filtrada
            and len(p.origenes)==2 and p.origenes[0] is propia and p.origenes[1] is cem
            and 0==p.minimo<=p.n==p.maximo<=2):
        return "buscar_mezcla_calfucura"
    if (p.clave.startswith(f"buscar:{j}:") and p.dueno_castillo==j
            and p.barajar_castillo_despues and len(p.origenes)==1 and p.origenes[0] is propia):
        return "buscar_castillo_propio"
    # Pulso Kaiju y rutas que usan el mismo repartidor: aún no se movió ninguna carta.
    if (p.clave==f"buscar_reparto:{j}:mano" and p.destino=="mano"
            and p.dueno_castillo==-1 and not p.origenes):
        return "elegir_destino_busqueda"
    return None

def busqueda_propia(g,j,v,acciones):
    """Serializa solo las cartas elegibles para ESTA búsqueda autorizada al asiento."""
    p=_pendiente_cartas(g,j)
    tipo=_titular_castillo(g,j,p)
    if tipo is None or p is None: return None
    candidatas=set(p.candidatos)
    if len(candidatas)!=len(p.candidatos) or not set(p.eleccion_uids)<=candidatas:
        return None
    # Se valida por zona física y propietario. No basta confiar en un prefijo de clave.
    integrantes={c.uid:c for c in g.state.jugadores[j].castillo
                 if c.owner==j and c.zona is Z.CASTILLO and c.def_id>=0}
    if tipo=="buscar_mezcla_calfucura":
        integrantes.update({c.uid:c for c in g.state.jugadores[j].cementerio
                            if c.owner==j and c.zona is Z.CEMENTERIO and c.def_id>=0})
    if not candidatas<=integrantes.keys():return None
    actual=frozenset(p.eleccion_uids)
    legales=[]
    for a in acciones:
        if a.tipo is not A.ELEGIR_CARTAS or not set(a.uids)<=candidatas or not actual<=set(a.uids):
            return None
        if len(a.uids) not in (len(actual),len(actual)+1):
            return None
        legales.append(a)
    if not legales or len(legales)>51: return None   # acotado por construcción LAB
    mostradas={u for a in legales for u in a.uids}
    datos={}
    for u in mostradas:
        c=integrantes[u]; d=g.db.get(c.def_id)
        e=g.db.ediciones.get(d.edicion_id) or {}
        datos[u]={"edicion":e.get("slug"),"numero":d.numero,"nombre":d.nombre,
                  "tipo":d.tipo.value,"coste_impreso":d.coste_oro}
        if tipo=="buscar_mezcla_calfucura":
            if d.tipo.value!="Aliado":return None
            datos[u]["origen"]=c.zona.value
    orden=sorted(datos,key=lambda u:(datos[u]["nombre"].casefold(),str(datos[u]["edicion"]),
                                     str(datos[u]["numero"]),u))
    refs={u:f"s{i+1}" for i,u in enumerate(orden)}
    menu=[]
    for a in legales:
        nuevo=next(iter(set(a.uids)-actual),None)
        if nuevo is None:
            menu.append((a,{"tipo":"confirmar_busqueda","cartas":[refs[u] for u in orden if u in actual]}))
        else:
            menu.append((a,{"tipo":"elegir_carta_busqueda","agregar":refs[nuevo]}))
    ranking={f:i for i,f in enumerate(refs.values())}
    menu.sort(key=lambda x:ranking.get(x[1].get("agregar"),-1))
    # Las referencias solo viven en la decisión; no se mezclan con la mesa/Mano general.
    contexto={"tipo":tipo,"candidatas":[{"ref":refs[u],**datos[u]} for u in orden],
              "seleccionadas":[refs[u] for u in orden if u in actual],
              "minimo":p.minimo,"maximo":p.maximo,
              "destino_indicado":_DESTINOS.get(p.destino)}
    # Contrato LAB auditado para Pulso y cualquier reparto exactamente
    # equivalente. No divulgar prompts, datos de Castillo fuera de la
    # búsqueda ni nombres que no estén en la misma elección autorizada.
    if p.reparto_castillo_lab == ("mano", "cementerio", 1, True, False):
        etapa=("elegir_a_mano" if tipo=="elegir_destino_busqueda" else "seleccionar_nombres_distintos")
        contexto["reparto"]={"etapa":etapa,"destino_principal":"Mano",
                             "principal_maximo":1,"destino_resto":"Cementerio",
                             "nombres_distintos":True}
        if tipo=="buscar_castillo_propio":
            contexto.pop("destino_indicado", None)
    return contexto,menu,refs

def marcas_eleccion_cartas(g,j,v):
    p=_pendiente_cartas(g,j)
    if p is None or p.candidatos_etiquetas:return None
    if not all(u in v.por_uid for u in (*p.candidatos,*p.eleccion_uids)):return None
    tipo=_SELECCIONES.get(p.clave.partition(":")[0],"elegir_cartas")
    ctx={"tipo":tipo,"minimo":p.minimo,"maximo":p.maximo,
         "seleccionadas":[v.por_uid[u] for u in p.eleccion_uids]}
    if (p.parametro=="repartir_uids" and not p.privada and p.minimo==0
            and all((c:=g._buscar_instancia(u)) is not None and c.zona is Z.CEMENTERIO
                    for u in p.candidatos)):
        if p.clave==f"repartir:{j}:0:barajar":
            ctx.update(tipo="repartir_cementerios",etapa=1,operacion="barajar",
                       operacion_siguiente="desterrar")
        elif p.clave==f"repartir:{j}:1:desterrar":
            ctx.update(tipo="repartir_cementerios",etapa=2,operacion="desterrar")
    # Estos roles describen el objetivo de una elección ya abierta. No
    # adelantan una respuesta ni afirman que el coste ya se pagó.
    roles={
        f"habilidad_objetivo:{j}:activada:baston_guerra_cancela_o_fuerza:aliado":
            "atacante_que_dejara_de_atacar",
        f"habilidad_objetivo:{j}:activada:baston_guerra_cancela_o_fuerza:aliados":
            "aliados_que_ganan_uno_de_fuerza",
        f"habilidad_objetivo:{j}:activada:baston_sube_aliado_o_totem:carta":
            "aliado_o_totem_a_tu_mano",
        f"habilidad_objetivo:{j}:activada:arpa_david_barajar:carta_rival":
            "carta_rival_de_coste_uno_o_menos_para_barajar",
    }
    if p.parametro=="objetivo" and not p.privada and p.clave in roles:
        ctx["operacion"]=roles[p.clave]
    if p.parametro=="objetivo" and not p.privada and p.jugador_programa==j:
        if p.clave==f"habilidad_objetivo:{j}:activada:demeter_obliga_bloquear:aliado":
            ctx.update(operacion="aliado_que_debe_bloquear_si_puede",
                       descripcion="El Démeter: el Aliado elegido debe bloquear este turno si puede.")
        if p.clave==f"habilidad_objetivo:{j}:etb:babel_silencia_y_baraja_suma_4:cartas":
            _presupuesto_torre(g,j,v,p,ctx)
    return ctx

def _presupuesto_torre(g,j,v,p,ctx):
    entrada=p.contexto_paso_pendiente.get("fuente")
    c=g._buscar_instancia(entrada) if type(entrada) is int else entrada
    def torre_publica(x):
        return (x is not None and getattr(x,"uid",None) in v.por_uid
                and x.zona is Z.LINEA_APOYO and x.jugador_de_juego==j
                and impresion(g,x)==("ayd_vigilantes","252"))
    if not torre_publica(c):
        return
    pasos=(g.habilidades.get(c.def_id) or {}).get("programa",())
    ranuras=[r for h in pasos if h.get("evento")=="etb"
             and h.get("clave")=="etb:babel_silencia_y_baraja_suma_4"
             for r in h.get("objetivos_declaracion",()) if r.get("clave")=="cartas"]
    if len(ranuras)!=1 or type(limite:=ranuras[0].get("suma_coste_max")) is not int:
        return
    ctx.update(operacion="silenciar_y_barajar_en_juego", fuente=v.por_uid[c.uid],
               descripcion="Torre de Babel: silenciar y luego Barajar las cartas elegidas.")
    cuentas={}
    for u in p.candidatos:
        x=g._buscar_instancia(u)
        if x is None or not x.zona.en_juego:
            return
        # Es el valor del validador del motor, no una decisión de reglas
        # sobre si una carta sin coste debería ser elegible oficialmente.
        n=g._suma_costes_objetivo((u,))
        if n is None:
            return
        cuentas[v.por_uid[u]]=n
    usado=g._suma_costes_objetivo(p.eleccion_uids)
    if type(usado) is int:
        ctx["presupuesto_coste"]={"maximo":limite,"seleccionado":usado,
                                 "restante":limite-usado,
                                 "coste_segun_motor":cuentas}


def objetivos_publicos_capturados(g,v,capturas,evento):
    anunciado={(q.get("uid"),q.get("zona")) for q in evento.get("objetivos",()) if type(q) is dict}
    publico=[]
    for o in capturas:
        if type(o) is not dict or type(o.get("uid")) is not int:
            continue
        u=o["uid"]; obj=g._buscar_instancia(u)
        if (obj and (u,o.get("zona")) in anunciado and obj.zona in _PUBLICAS
                and obj.zona.value==o.get("zona") and obj.identidad_copia==o.get("identidad_copia")
                and u in v.por_uid):
            publico.append(v.por_uid[u])
    return publico

_LUCY="etb:lucy_convierte_sombra_y_controla"
_CONDE="activada:conde_dracula_anula_talisman_o_totem"

def _capturas_disparo_por_declaracion(g,c,marco,clave,ranura="carta"):
    # El token de declaración encadena las referencias del Paso E.
    # No confundirlo con el token independiente del marco Paso D.
    def recorrer(pasos):
        for h in pasos:
            if type(h) is not dict:
                continue
            if h.get("op")=="declarar_objetivos_habilidad":
                yield h.get("params") or {}
            yield from recorrer(h.get("pasos",()))
    ops=[h for h in recorrer(marco.programa_efecto) if h.get("clave")==clave
         and h.get("fuente_uid")==c.uid and type(h.get("d_decl")) is int]
    if len(ops)!=1:
        return ()
    return g._objetivos_decl.get(ops[0]["d_decl"],{}).get(ranura,())

def _rafael_botar_coste_publico(g,marco,c):
    """Sólo la declaración pública de Rafael, no una referencia al Castillo."""
    if (c is None or marco is not g._marco_ambito_actual()
            or marco.tipo!="activada" or marco.en_e or marco.cancelada
            or marco.clave!="activada:rafael_barajarlo"
            or impresion(g,c)!=("ayd_vigilantes","3") or c.zona is not Z.CASTILLO
            or marco.objetivos or marco.programa_efecto!=({"v":"botar","params":{"n":4,"a":"rival"}},)):
        return None
    ev=[x for x in g.eventos_publicos() if x.get("carta")==c.uid
        and x.get("turno")==g.state.turno
        and x.get("tipo") in ("mover","habilidad_activada")]
    if len(ev)<2:
        return None
    pago,decl=ev[-2:]
    if (pago.get("tipo")!="mover" or pago.get("razon")!="coste_barajar"
            or pago.get("de") not in (Z.LINEA_DEFENSA.value,Z.LINEA_ATAQUE.value)
            or pago.get("a")!=Z.CASTILLO.value or not pago.get("identidad_publica")
            or pago.get("controlador_previo")!=marco.controlador
            or decl.get("tipo")!="habilidad_activada" or decl.get("clave")!=marco.clave
            or decl.get("jugador")!=marco.controlador or decl.get("opcion")!="botar"
            or pago["tick"]>=decl["tick"]):
        return None
    return {"tipo":"habilidad_publica","asiento":marco.controlador,
            "nombre":"Rafael","edicion":"ayd_vigilantes","numero":"003",
            "motivo_publico":"activada","modo":"rafael_botar","objetivos_publicos":[],
            "coste_publico":{"accion":"barajar_esta_carta","oro":0},
            "efecto_publico":"oponente_bota_cuatro"}


def modo_ataque_bandido_publico(g,m,c):
    """La rama se publicó al declarar la jugada; no mira candidatos."""
    if (m.coste_pagado is None or m.anulada or c is None
            or c.identidad_copia!=m.identidad_copia or impresion(g,c)!=("libertadores","2114")):
        return None
    ev=[e for e in g.eventos_publicos() if e.get("carta")==m.uid
        and e.get("jugador")==m.controlador and e.get("turno")==g.state.turno]
    inicio=next((i for i in range(len(ev)-1,-1,-1) if ev[i].get("tipo")=="jugada_declarada"),None)
    if inicio is None:
        return None
    val=[e.get("modo") for e in ev[inicio+1:] if e.get("tipo")=="talisman_modo_elegido"]
    return val[0] if len(val)==1 and val[0] in ("buscar_bandido","jugar_arma_o_totem") else None


def _karnstein_destruido_publico(g,v,m,c):
    """El coste sacó la fuente del juego; conserva la jugada ya pública."""
    from myl.engine.marcos import MarcoJugada

    if (c is None or m is not g._marco_ambito_actual() or m.tipo!="activada"
            or m.en_e or m.cancelada or m.clave!="activada:karnstein_destruir_anular"
            or impresion(g,c)!=("dracula","1205") or c.zona is not Z.CEMENTERIO
            or c.uid not in v.por_uid or len(m.objetivos)!=1):
        return None
    captura=m.objetivos[0]
    if not isinstance(captura,dict) or type(captura.get("marco")) is not int:
        return None
    objetivo=g._marco_por_id(captura["marco"])
    if not isinstance(objetivo,MarcoJugada) or objetivo.anulada or objetivo.coste_pagado is None:
        return None
    x=g._buscar_instancia(objetivo.uid)
    if (x is None or x.def_id<0 or objetivo.uid!=captura.get("uid")
            or x.identidad_copia!=objetivo.identidad_copia
            or x.identidad_copia!=captura.get("identidad_copia")):
        return None
    evs=g.eventos_publicos()
    ev=[e for e in evs if e.get("carta")==c.uid and e.get("turno")==g.state.turno
        and e.get("tipo") in ("mover","habilidad_activada","objetivos_declarados")]
    if len(ev)<3:
        return None
    pago,decl,objs=ev[-3:]
    if (pago.get("tipo")!="mover" or pago.get("razon")!="coste_destruir"
            or pago.get("de")!=Z.LINEA_APOYO.value or pago.get("a")!=Z.CEMENTERIO.value
            or not pago.get("identidad_publica") or pago.get("controlador_previo")!=m.controlador
            or decl.get("tipo")!="habilidad_activada" or decl.get("jugador")!=m.controlador
            or decl.get("clave")!=m.clave or objs.get("tipo")!="objetivos_declarados"
            or objs.get("jugador")!=m.controlador or objs.get("clave")!=m.clave
            or not any(y.get("uid")==x.uid for y in objs.get("objetivos",()) if isinstance(y,dict))):
        return None
    def_imp=g.db.get(x.def_id);ed,num=impresion(g,x)
    cab=next((e for e in reversed(evs) if e.get("tipo")=="jugada_declarada"
              and e.get("carta")==x.uid and e.get("turno")==g.state.turno
              and e.get("jugador")==objetivo.controlador and e.get("nombre")==def_imp.nombre),None)
    if cab is None or not cab["tick"]<pago["tick"]<decl["tick"]<objs["tick"]:
        return None
    pub={"tipo":"jugada_publica","nombre":def_imp.nombre,"edicion":ed,
         "numero":def_imp.numero,"asiento":objetivo.controlador}
    modo=modo_ataque_bandido_publico(g,objetivo,x)
    if modo is not None:pub["modo"]=modo
    return {"tipo":"habilidad_publica","asiento":m.controlador,"fuente":v.por_uid[c.uid],
            "motivo_publico":"activada","nombre":g.state.nombre_de(c),"edicion":"dracula",
            "numero":"1205","modo":"karnstein_destruir_anular","objetivos_publicos":[],
            "objetivo_publico":pub,"coste_publico":{"accion":"destruir_esta_carta","oro":0}}


def _lanza_argenta_pagada_publica(g,v,m,c):
    """Describe una cancelación ya pública tras el reciclaje del coste."""
    p=g.elecciones[0] if g.elecciones else None
    if (p is None or p.tipo.value!="respuesta" or p.marco!=m.id
            or m is not g._marco_ambito_actual() or m.en_e or m.cancelada
            or m.tipo!="activada" or m.clave!="activada:lanza_argenta_destruirla"
            or m.programa_efecto!=({"v":"cancelar","params":{}},) or m.objetivos
            or c is None or c.zona is not Z.CASTILLO
            or impresion(g,c)!=("ayd_vigilantes","235") or c.uid in v.por_uid):
        return None
    objetivo=g._marco_por_id(m.responde_a)
    if (not isinstance(objetivo,MarcoHabilidad) or objetivo.en_e or objetivo.cancelada
            or objetivo.tipo!="activada" or objetivo.controlador!=m.controlador
            or objetivo.clave!="activada:craneo_duvel_tope_y_fondo"):
        return None
    x=g._buscar_instancia(objetivo.fuente)
    if (x is None or impresion(g,x)!=("titanes","4098") or x.uid not in v.por_uid
            or x.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO) or x.identidad_copia!=objetivo.identidad):
        return None
    ev=[e for e in g.eventos_publicos() if e.get("turno")==g.state.turno]
    f=[e for e in ev if e.get("carta")==c.uid
       and e.get("tipo") in ("mover","habilidad_activada")]
    if len(f)<3:
        return None
    pago,decl,barajado=f[-3:]
    if (pago.get("tipo")!="mover" or pago.get("razon")!="coste_destruir"
            or pago.get("de")!=Z.LINEA_APOYO.value or pago.get("a")!=Z.CEMENTERIO.value
            or not pago.get("identidad_publica") or pago.get("controlador_previo")!=m.controlador
            or decl.get("tipo")!="habilidad_activada" or decl.get("clave")!=m.clave
            or decl.get("jugador")!=m.controlador or decl.get("opcion")!="cancelar"
            or barajado.get("tipo")!="mover" or barajado.get("razon")!="barajada"
            or barajado.get("de")!=Z.CEMENTERIO.value or barajado.get("a")!=Z.CASTILLO.value
            or not barajado.get("identidad_publica")
            or not pago["tick"]<decl["tick"]<barajado["tick"]):
        return None
    t=next((e for e in reversed(ev) if e.get("tipo")=="habilidad_activada"
            and e.get("carta")==x.uid and e.get("clave")==objetivo.clave
            and e.get("jugador")==objetivo.controlador),None)
    if t is None or t["tick"]>=pago["tick"]:
        return None
    return {"tipo":"habilidad_publica","asiento":m.controlador,
            "nombre":"Lanza Argenta","edicion":"ayd_vigilantes","numero":"235",
            "motivo_publico":"activada","modo":"lanza_argenta_cancelar",
            "objetivos_publicos":[v.por_uid[x.uid]],
            "objetivo_publico":{"tipo":"habilidad_publica","nombre":"Cráneo de Duvel",
                                "edicion":"titanes","numero":"4098","asiento":objetivo.controlador},
            "coste_publico":{"accion":"destruir_esta_carta","oro":0}}

def _sacrificio_solar_pagado_publico(g,v,m,c):
    """La declaración prueba el nombre/mode de la habilidad, no qué hay en Castillo."""
    if (c is None or impresion(g,c) not in {("titanes","4002"),("titanes","4029"),("dracula","1209"),("ayd_vigilantes","272"),("ayd_vigilantes","290")}
            or c.zona is not Z.CASTILLO or c.owner!=m.controlador or m.tipo!="activada"
            or m.en_e or m.cancelada or m.clave!="activada:sacrificio_solar_desterrar_o_barajar"):
        return None
    ev=[e for e in g.eventos_publicos() if e.get("turno")==g.state.turno
        and e.get("jugador")==m.controlador]
    inicio=next((i for i in range(len(ev)-1,-1,-1) if ev[i].get("tipo")=="habilidad_activada"
        and ev[i].get("clave")==m.clave and ev[i].get("carta")==c.uid
        and str(ev[i].get("nombre") or "").casefold()=="sacrificio solar" and not ev[i].get("suprimida")
        and ev[i].get("opcion") in ("desterrar","barajar")),None)
    if inicio is None:
        return None
    pago=next((x for x in reversed(ev[:inicio]) if x.get("tipo")=="coste_accion"
        and x.get("accion")=="barajar" and x.get("cartas")==[c.uid] and x.get("oro")==1),None)
    if pago is None:
        return None
    declaracion=next((x for x in ev[inicio+1:] if x.get("tipo")=="objetivos_declarados"
        and x.get("carta")==c.uid and x.get("clave")==m.clave and x.get("tipo_habilidad")=="activada"),{})
    ed,num=impresion(g,c)
    return {"tipo":"habilidad_publica","motivo_publico":"activada","asiento":m.controlador,
            "nombre":ev[inicio]["nombre"],"edicion":ed,"numero":num,"modo":ev[inicio]["opcion"],
            "objetivos_publicos":objetivos_publicos_capturados(g,v,m.objetivos,declaracion),
            "coste_publico":{"accion":"barajar_la_fuente","oro":1}}


def _gorm_en_mano_declarado(g,v,m,c):
    if (c is None or impresion(g,c)!=("titanes","4073") or c.zona is not Z.MANO
            or c.owner!=m.controlador or c.identidad_copia!=m.identidad
            or m.tipo!="activada" or m.en_e or m.cancelada
            or m.clave!="act:almirante_gorm_prevenir_y_jugar"):
        return None
    ev=[e for e in g.eventos_publicos() if e.get("turno")==g.state.turno
        and e.get("jugador")==m.controlador and e.get("carta")==c.uid]
    i=next((k for k in range(len(ev)-1,-1,-1) if ev[k].get("tipo")=="habilidad_activada"
        and ev[k].get("nombre")=="Almirante Gorm" and ev[k].get("clave")==m.clave
        and not ev[k].get("suprimida")),None)
    if i is None:
        return None
    pago=next((x for x in reversed(ev[:i]) if x.get("tipo")=="coste_pagado"
        and x.get("motivo")==f"habilidad {m.clave}" and type(x.get("coste")) is int
        and x["coste"]>=1),None)
    if pago is None:
        return None
    decl=next((x for x in ev[i+1:] if x.get("tipo")=="objetivos_declarados"
        and x.get("clave")==m.clave and x.get("tipo_habilidad")=="activada"),{})
    return {"tipo":"habilidad_publica","motivo_publico":"activada","asiento":m.controlador,
            "nombre":ev[i]["nombre"],"edicion":"titanes","numero":"4073",
            "objetivos_publicos":objetivos_publicos_capturados(g,v,m.objetivos,decl),
            "coste_impreso_activacion":{"oro":1}}


def _titanes_pago_fuente_s36(g,v,m,c):
    """Contextos exactos que ya revelaron la fuente en el pago/declaración."""
    if c is None or m.tipo!="activada" or m.en_e or m.cancelada or c.owner!=m.controlador:
        return None
    imp=impresion(g,c)
    k=m.clave
    ev=[e for e in g.eventos_publicos() if e.get("turno")==g.state.turno
        and e.get("jugador")==m.controlador and e.get("carta")==c.uid]
    i=next((i for i in range(len(ev)-1,-1,-1) if ev[i].get("tipo")=="habilidad_activada"
            and ev[i].get("clave")==k and not ev[i].get("suprimida")),None)
    if i is None:
        return None
    if any(e.get("tipo") in ("mover","convertir") for e in ev[i+1:]):
        return None
    extra={}
    if imp==("titanes","4072") and k=="activada:kai_pendragon_cancela_y_entra":
        if c.zona is not Z.MANO or c.identidad_copia!=m.identidad:
            return None
        pago=next((e for e in reversed(ev[:i]) if e.get("tipo")=="coste_pagado"
                   and e.get("motivo")==f"habilidad {k}"
                   and type(e.get("coste")) is int and e["coste"]>=1),None)
        if pago is None:
            return None
        # La identidad anunciada de Kai es pública; ni su UID, ni su
        # referencia de Mano, ni la identidad del resto de la Mano lo son.
        extra={"coste_oro_pagado":pago["coste"],"origen_publicado":"Mano"}
    else:
        if c.uid not in v.por_uid or c.zona not in _PUBLICAS:
            return None
        mov=next((e for e in reversed(ev[:i]) if e.get("tipo")=="mover"),{})
        if imp==("titanes","4060") and k=="activada:sumi_descarta_da_exhumar":
            if (c.zona not in (Z.CEMENTERIO,Z.DESTIERRO) or mov.get("razon")!="descartada"
                    or mov.get("de")!=Z.MANO.value or mov.get("a")!=c.zona.value
                    or mov.get("identidad_publica") is not True):
                return None
            extra={"fuente":v.por_uid[c.uid],"coste_publico":"descartar_esta_carta"}
        elif (imp==("titanes","4054") and k=="activada:perla_sangre_buscar_aliado"
                and c.zona is Z.ORO_PAGADO and mov.get("razon")=="coste_pagar_fuente"
                and mov.get("de")==Z.RESERVA_ORO.value and mov.get("a")==Z.ORO_PAGADO.value
                and mov.get("identidad_publica") is True):
            extra={"fuente":v.por_uid[c.uid],"coste_publico":"pagar_esta_perla"}
        else:
            return None
    decl=next((e for e in ev[i+1:] if e.get("tipo")=="objetivos_declarados"
               and e.get("clave")==k and e.get("tipo_habilidad")=="activada"),{})
    return {"tipo":"habilidad_publica","motivo_publico":"activada","asiento":m.controlador,
            "nombre":ev[i]["nombre"],"edicion":imp[0],"numero":imp[1],
            "objetivos_publicos":objetivos_publicos_capturados(g,v,m.objetivos,decl),
            **extra}


def _poeta_desterrado_publico(g,v,m,c):
    """DRAC 077-109 C: contexto D de activada pagada desde Mano/Cementerio."""
    if (c is None or impresion(g,c)!=("dracula","1096")
            or c.owner!=m.controlador or c.zona is not Z.DESTIERRO
            or c.uid not in v.por_uid or m.tipo!="activada" or m.en_e or m.cancelada
            or m.clave!="activada:poeta_desterrarse_subir_totem"
            or len(m.objetivos)!=1 or m.objetivos[0].get("ref")!="poeta_totem_cementerio"):
        return None
    ev=g.eventos_publicos()
    i=next((i for i in range(len(ev)-1,-1,-1) if
        ev[i].get("tipo")=="habilidad_activada" and ev[i].get("clave")==m.clave
        and ev[i].get("carta")==c.uid and ev[i].get("jugador")==m.controlador
        and ev[i].get("turno")==g.state.turno and not ev[i].get("suprimida")),None)
    if i is None:
        return None
    mov=next((x for x in reversed(ev) if x.get("tipo")=="mover"
              and x.get("carta")==c.uid),{})
    if (mov.get("identidad_publica") is not True or mov.get("razon")!="coste_desterrar"
            or mov.get("dueno")!=m.controlador or mov.get("turno")!=g.state.turno
            or mov.get("de") not in (Z.MANO.value,Z.CEMENTERIO.value)
            or mov.get("a")!=Z.DESTIERRO.value
            or mov.get("tick",0)>=ev[i].get("tick",0)):
        return None
    decl=next((x for x in ev[i+1:] if x.get("tipo")=="objetivos_declarados"
               and x.get("clave")==m.clave and x.get("carta")==c.uid
               and x.get("jugador")==m.controlador and x.get("tipo_habilidad")=="activada"
               and x.get("turno")==g.state.turno),None)
    if decl is None:
        return None
    cap=m.objetivos[0]
    if not any(x.get("ref")=="poeta_totem_cementerio" and x.get("uid")==cap.get("uid")
               and x.get("zona")==Z.CEMENTERIO.value for x in decl.get("objetivos",())):
        return None
    return {"tipo":"habilidad_publica","asiento":m.controlador,
            "motivo_publico":"activada","fuente":v.por_uid[c.uid],
            "nombre":g.db.get(c.def_id).nombre,"edicion":"dracula","numero":"1096",
            "zona_fuente":Z.DESTIERRO.value,
            "modo":"subir_totem_cementerio_propio",
            "coste_publico":{"accion":"desterrar_fuente","oro":0},
            "objetivos_publicos":objetivos_publicos_capturados(g,v,m.objetivos,decl)}


def _mortaja_fondo_publico(g,v,m,c):
    if (c is None or impresion(g,c)!=("dracula","1100") or c.owner!=m.controlador
            or c.zona is not Z.CASTILLO or m.tipo!="activada" or m.en_e
            or m.cancelada or m.clave!="activada:mortaja_mano_fondo_sube"):
        return None
    ev=[e for e in g.eventos_publicos() if e.get("turno")==g.state.turno
        and e.get("jugador")==m.controlador]
    i=next((k for k in range(len(ev)-1,-1,-1) if ev[k].get("tipo")=="habilidad_activada"
        and ev[k].get("clave")==m.clave and ev[k].get("carta")==c.uid
        and str(ev[k].get("nombre") or "").casefold()=="mortaja" and not ev[k].get("suprimida")),None)
    if i is None:
        return None
    pago=next((x for x in ev[i+1:] if x.get("tipo")=="coste_accion"
        and x.get("accion")=="poner_en_castillo" and x.get("cartas")==[c.uid]
        and x.get("posicion")=="fondo" and x.get("oro")==1),None)
    if pago is None:
        return None
    decl=next((x for x in ev[i+1:] if x.get("tipo")=="objetivos_declarados"
        and x.get("carta")==c.uid and x.get("clave")==m.clave and x.get("tipo_habilidad")=="activada"),{})
    # Identidad de la activacion ya declarada; no revelar uid, orden ni otra carta.
    return {"tipo":"habilidad_publica","asiento":m.controlador,"motivo_publico":"activada",
            "nombre":ev[i]["nombre"],"edicion":"dracula","numero":"1100","modo":"subir_no_talismanes",
            "coste_publico":{"accion":"poner_fuente_al_fondo","oro":1},
            "objetivos_publicos":objetivos_publicos_capturados(g,v,m.objetivos,decl)}


def _urias_autopago_publico(g,v,m,c):
    if (c is None or impresion(g,c)!=("dracula","1064")
            or c.zona is not Z.CASTILLO or m.tipo!="disparada"
            or m.en_e or m.cancelada or m.clave!="dano_aliado:urias_baraja_y_convierte"):
        return None
    ev=[e for e in g.eventos_publicos() if e.get("turno")==g.state.turno]
    i=next((k for k in range(len(ev)-1,-1,-1) if ev[k].get("tipo")=="dano_aliado_dispara"
        and ev[k].get("carta")==c.uid and ev[k].get("jugador")==m.controlador
        and m.clave in ev[k].get("habilidades",()) and not ev[k].get("suprimida")),None)
    if i is None:
        return None
    vistos=ev[i+1:]
    declaracion=next((x for x in vistos if x.get("tipo")=="objetivos_declarados"
        and x.get("jugador")==m.controlador and x.get("carta")==c.uid
        and x.get("clave")==m.clave and x.get("tipo_habilidad")=="disparada"),{})
    pago=next((x for x in vistos if x.get("tipo")=="coste_accion"
        and x.get("accion")=="barajar" and x.get("jugador")==m.controlador
        and x.get("cartas")==[c.uid]),None)
    ultimo=next((x for x in reversed(vistos) if x.get("tipo")=="mover" and x.get("carta")==c.uid),{})
    if (pago is None or ultimo.get("razon")!="coste_barajar"
            or ultimo.get("a")!=Z.CASTILLO.value or ultimo.get("identidad_publica") is not True
            or ultimo.get("controlador_previo")!=m.controlador
            or ultimo.get("de") not in (Z.LINEA_DEFENSA.value,Z.LINEA_ATAQUE.value,Z.LINEA_APOYO.value)):
        return None
    return {"tipo":"habilidad_publica","asiento":m.controlador,"motivo_publico":"daño_de_aliado",
            "nombre":ev[i]["nombre"],"edicion":"dracula","numero":"1064",
            "coste_publico":{"accion":"barajar_fuente"},
            "objetivos_publicos":objetivos_publicos_capturados(g,v,m.objetivos,declaracion)}


def _reina_ana_movida_declarada(g,v,m,c):
    """Only the accepted exact movement task during D, no hidden card ref."""
    if (c is None or m.tipo!="disparada" or m.en_e or m.cancelada
            or m.clave!="movida:reina_ana_barajada_jugarla"
            or impresion(g,c)!=("dracula","1061") or c.owner!=m.controlador
            or c.zona is not Z.CASTILLO or c.uid in v.por_uid
            or c.identidad_copia!=m.identidad or m.objetivos):
        return None
    ev=g.eventos_para(m.controlador)
    if not any(x.get("tipo")=="movida_dispara" and x.get("carta")==c.uid
               and x.get("jugador")==m.controlador and x.get("turno")==g.state.turno
               and x.get("origen")==Z.MANO.value and x.get("destino")==Z.CASTILLO.value
               and x.get("motivo_movida")=="barajada" and not x.get("suprimida")
               and "movida_carta" not in x and m.clave in x.get("habilidades",())
               for x in ev):
        return None
    return {"tipo":"habilidad_publica","asiento":m.controlador,
            "nombre":"REINA ANA","edicion":"dracula","numero":"1061",
            "motivo_publico":"barajada_de_mano",
            "efecto_publico":"jugar_la_misma_copia_con_coste_reducido_en_un_oro",
            "objetivos_publicos":[]}


def _lib_barajada_movida_declarada(g,v,m,c):
    """Only the accepted exact movement task during D, no hidden card ref."""
    if (c is None or m.tipo!="disparada" or m.en_e or m.cancelada
            or (*impresion(g,c),m.clave) not in (('libertadores', '2057', 'movida:pincoy_barajado_jugar_pagando'), ('libertadores', '2059', 'movida:kanillu_barajado_jugar_sin_coste'), ('libertadores', '2101', 'movida:laftrache_barajado_jugar_reducido'))
             or c.owner!=m.controlador
            or c.zona is not Z.CASTILLO or c.uid in v.por_uid
            or c.identidad_copia!=m.identidad or m.objetivos):
        return None
    ev=g.eventos_para(m.controlador)
    if not any(x.get("tipo")=="movida_dispara" and x.get("carta")==c.uid
               and x.get("jugador")==m.controlador and x.get("turno")==g.state.turno
               and x.get("origen")==Z.MANO.value and x.get("destino")==Z.CASTILLO.value
               and x.get("motivo_movida")=="barajada" and not x.get("suprimida")
               and "movida_carta" not in x and m.clave in x.get("habilidades",())
               for x in ev):
        return None
    nombre,modo={('libertadores', '2057', 'movida:pincoy_barajado_jugar_pagando'): ('Pincoy', 'pagando su coste'), ('libertadores', '2059', 'movida:kanillu_barajado_jugar_sin_coste'): ('Kanillu', 'sin pagar su coste'), ('libertadores', '2101', 'movida:laftrache_barajado_jugar_reducido'): ('Laftrache', 'reduciendo su coste en un Oro')}[(*impresion(g,c),m.clave)]
    return {"tipo":"habilidad_publica","asiento":m.controlador,
            "nombre":nombre,"edicion":"libertadores","numero":impresion(g,c)[1],
            "motivo_publico":"barajada_de_mano",
            "efecto_publico":f"jugar_la_misma_copia {modo}",
            "objetivos_publicos":[]}


_SALIDAS_F65={
    ("dracula","1043"):"salida:strigoi_destierra_coste_3",
    ("dracula","1006"):"salida_aliado:vlad_empalador_baraja_y_bota",
    ("dracula","1025"):"salida_aliado:vlad_empalador_reimpresion_baraja_y_bota",
}
def salida_f65_testigo(g,c,clave,actor):
    """Internal historical witness. Never serialize the movement UID."""
    if (c is None or impresion(g,c) not in _SALIDAS_F65
            or _SALIDAS_F65[impresion(g,c)]!=clave
            or c.zona not in (Z.MANO,Z.CASTILLO,Z.CEMENTERIO,Z.DESTIERRO)):
        return None
    ev=g.eventos_publicos()
    m_idx=next((i for i in range(len(ev)-1,-1,-1)
                 if ev[i].get("tipo")=="mover" and ev[i].get("carta")==c.uid),None)
    if m_idx is None:return None
    mov=ev[m_idx]
    if (mov.get("turno")!=g.state.turno or mov.get("identidad_publica") is not True
            or mov.get("controlador_previo")!=actor
            or mov.get("de") not in (Z.LINEA_DEFENSA.value,Z.LINEA_ATAQUE.value,Z.LINEA_APOYO.value)
            or mov.get("a")!=c.zona.value):
        return None
    es_strigoi=clave.startswith("salida:")
    tipo="salida_dispara" if es_strigoi else "salida_aliado_dispara"
    candidatos=[(i,x) for i,x in enumerate(ev[m_idx+1:],m_idx+1)
                 if x.get("tipo")==tipo and x.get("carta")==c.uid
                 and x.get("turno")==g.state.turno and not x.get("suprimida")
                 and clave in x.get("habilidades",())
                 and x.get("jugador") in (actor,c.owner)
                 and (x.get("controlador_previo")==actor if es_strigoi else x.get("sale")==c.uid)]
    if len(candidatos)!=1:return None
    i,tarea=candidatos[0]
    if (not tarea.get("nombre") or tarea.get("tick",0)<=mov.get("tick",0)
            or tarea.get("motivo_salida")!=mov.get("razon")):return None
    return ev,i,tarea

def _salida_f65_declarada(g,v,m,c):
    if (m.tipo!="disparada" or m.en_e or m.cancelada or m is not g._marco_ambito_actual()):
        return None
    testigo=salida_f65_testigo(g,c,m.clave,m.controlador)
    if testigo is None:return None
    ev,i,tarea=testigo
    declaracion=next((x for x in ev[i+1:] if x.get("tipo")=="objetivos_declarados"
                    and x.get("carta")==c.uid and x.get("jugador")==m.controlador
                    and x.get("clave")==m.clave and x.get("turno")==g.state.turno
                    and x.get("tipo_habilidad")=="disparada"),{})
    capturas=m.objetivos
    ref="strigoi_objetivo_en_juego" if m.clave.startswith("salida:") else "vlad_barajar_carta"
    if not capturas:
        capturas=_capturas_disparo_por_declaracion(g,c,m,m.clave,ref)
    if capturas and not declaracion:return None
    resultado={"tipo":"habilidad_publica","asiento":m.controlador,
        "nombre":tarea["nombre"],"edicion":"dracula","numero":impresion(g,c)[1],
        "motivo_publico":"salida_del_juego",
        "objetivos_publicos":objetivos_publicos_capturados(g,v,capturas,declaracion)}
    # Historical name is fair; only public zones can carry current ref.
    if c.zona in _PUBLICAS and c.uid in v.por_uid:
        resultado["fuente"]=v.por_uid[c.uid]
    return resultado


def _hy_brasil_pago_publico_f69(g,v,m,c):
    """Only after payment and public declaration; never inspect either hand."""
    from myl.engine.marcos import MarcoJugada
    if (c is None or impresion(g,c)!=("dracula","1176") or c.zona is not Z.LINEA_APOYO
            or c.jugador_de_juego!=m.controlador or c.identidad_copia!=m.identidad
            or c.uid not in v.por_uid or m.tipo!="activada" or m.en_e or m.cancelada
            or m.clave!="activada:hy_brasil_anular_talisman_o_totem" or len(m.objetivos)!=1):
        return None
    cap=m.objetivos[0]
    if cap.get("ref")!="jugada":return None
    padre=g._marco_por_id(cap.get("marco"))
    if (not isinstance(padre,MarcoJugada) or padre.uid!=cap.get("uid")
            or padre.id!=m.responde_a or padre.en_e or padre.anulada
            or cap.get("identidad_copia") is None
            or (padre.identidad_copia is not None and padre.identidad_copia!=cap.get("identidad_copia"))):
        return None
    ev=[e for e in g.eventos_publicos() if e.get("turno")==g.state.turno]
    actor=m.controlador
    i=next((i for i in range(len(ev)-1,-1,-1) if ev[i].get("tipo")=="habilidad_activada"
             and ev[i].get("carta")==c.uid and ev[i].get("jugador")==actor
             and ev[i].get("clave")==m.clave and not ev[i].get("suprimida")
             and ev[i].get("opcion") in ("talisman","totem")),None)
    if i is None:return None
    modo=ev[i]["opcion"]
    # Exact actor, closest prior cost, no other activation in between.
    h=next((k for k in range(i-1,-1,-1) if ev[k].get("jugador")==actor
            and ev[k].get("tipo") in ("coste_accion","habilidad_activada")),None)
    if h is None:return None
    pago=ev[h]; us=pago.get("cartas",[])
    if (pago.get("tipo")!="coste_accion" or pago.get("accion")!="desterrar"
            or pago.get("n")!=1 or len(us)!=1 or pago.get("oro")!=0):return None
    u=us[0]
    mov=next((e for e in ev[h+1:i] if e.get("tipo")=="mover" and e.get("carta")==u
              and e.get("jugador")==actor and e.get("dueno")==actor and e.get("razon")=="coste_desterrar"
              and e.get("de")==Z.MANO.value and e.get("a")==Z.DESTIERRO.value
              and e.get("identidad_publica") is True),None)
    if mov is None:return None
    decl=next((e for e in ev[i+1:] if e.get("tipo")=="objetivos_declarados"
             and e.get("carta")==c.uid and e.get("jugador")==actor
             and e.get("clave")==m.clave and e.get("tipo_habilidad")=="activada"
             and any(x.get("ref")=="jugada" and x.get("uid")==padre.uid for x in e.get("objetivos",()))),None)
    cab=next((e for e in reversed(ev[:h]) if e.get("tipo")=="jugada_declarada"
             and e.get("jugador")==padre.controlador and e.get("carta")==padre.uid),None)
    if decl is None or cab is None:return None
    objetivo=g._buscar_instancia(padre.uid)
    # Same contract as _marco_objetivo_vigente: the captured identity was
    # materialized during the child's A; parent may have a lazy None snapshot.
    if (objetivo is None or not objetivo.jugandose
            or objetivo.identidad_copia!=cap.get("identidad_copia")):
        return None
    defn=g.db.get(objetivo.def_id); imp=impresion(g,objetivo)
    if imp is None or cab.get("nombre")!=defn.nombre:return None
    # The target was publicly declared as a play. Do not emit its hand token,
    # even if visible to owner. Emit cost count; actual paid card only if it is
    # STILL in public Destierro and has a view ref, never if it later hid.
    costo={"accion":"desterrar_de_mano","cantidad":1}
    pagada=g._buscar_instancia(u)
    if pagada is not None and pagada.zona is Z.DESTIERRO and u in v.por_uid:
        costo["cartas"]=[v.por_uid[u]]
    return {"tipo":"habilidad_publica","asiento":actor,"fuente":v.por_uid[c.uid],
            "nombre":"HY BRASIL","edicion":"dracula","numero":"1176","motivo_publico":"activada",
            "texto_impreso":texto_impreso_efectivo(g,g.db.get(c.def_id))[:680],"modo":"hy_brasil_anular_"+modo,
            "objetivos_publicos":[],"objetivo_publico":{"tipo":"jugada_publica","asiento":padre.controlador,
                "nombre":cab["nombre"],"edicion":imp[0],"numero":imp[1]},"coste_publico":costo}


def _cochero_dano_autopago_publico(g,v,m,c):
    """Actual D frame, prior known source, no current Castle reference."""
    if (c is None or impresion(g,c)!=("dracula","1040") or c.zona is not Z.CASTILLO
            or c.uid in v.por_uid or m.tipo!="disparada" or m.en_e or m.cancelada
            or m.clave!="dano:cochero_baraja_destruye_o_juega"
            or not g.elecciones or g.elecciones[0].tipo.value!="respuesta"
            or g._marco_por_id(g.elecciones[0].marco) is not m):
        return None
    # The chosen mode is bound in the declared program, not inferred from
    # how many targets exist, or from cards seen in a hand.
    cuerpos=[p for p in m.programa_efecto if isinstance(p,dict)
        and p.get("clave")==m.clave and p.get("evento")=="dano_combate"]
    if len(cuerpos)!=1:return None
    pasos=[x.get("params") or {} for x in cuerpos[0].get("pasos",())
           if isinstance(x,dict) and x.get("op")=="modo_declarado"]
    if len(pasos)!=1:return None
    q=pasos[0];modos=q.get("modos") or {}
    if set(modos)!={"destruir","jugar"} or type(q.get("d_decl")) is not int:return None
    modo=g._modos_decl.get(q["d_decl"])
    if modo not in modos:return None
    if (modo=="destruir" and (len(m.objetivos)!=1 or m.objetivos[0].get("ref")!="carta")
            or modo=="jugar" and m.objetivos):
        return None
    ev=[e for e in g.eventos_publicos() if e.get("turno")==g.state.turno]
    i=next((k for k in range(len(ev)-1,-1,-1) if ev[k].get("tipo")=="dano_combate_dispara"
        and ev[k].get("carta")==c.uid and ev[k].get("jugador")==m.controlador
        and (m.clave in ev[k].get("habilidades",()) or m.clave==ev[k].get("habilidad"))
        and not ev[k].get("suprimida")),None)
    if i is None:return None
    vistos=ev[i+1:]
    pago=next((x for x in vistos if x.get("tipo")=="coste_accion"
        and x.get("accion")=="barajar" and x.get("jugador")==m.controlador
        and x.get("cartas")==[c.uid] and x.get("n")==1),None)
    ultimo=next((x for x in reversed(vistos) if x.get("tipo")=="mover" and x.get("carta")==c.uid),{})
    if (pago is None or ultimo.get("razon")!="coste_barajar"
            or ultimo.get("de")!=Z.LINEA_ATAQUE.value or ultimo.get("a")!=Z.CASTILLO.value
            or ultimo.get("identidad_publica") is not True or ultimo.get("def_id")!=c.def_id
            or ultimo.get("controlador_previo")!=m.controlador
            or not pago.get("tick",-1)<ultimo.get("tick",-1)):
        return None
    publico=[]
    if modo=="destruir":
        declaracion=next((x for x in vistos if x.get("tipo")=="objetivos_declarados"
            and x.get("jugador")==m.controlador and x.get("carta")==c.uid
            and x.get("clave")==m.clave and x.get("tipo_habilidad")=="disparada"
            and x.get("tick",-1)<pago.get("tick",-1)),None)
        cap=m.objetivos[0]
        if declaracion is None or not any(type(x) is dict and x.get("ref")=="carta"
                and x.get("uid")==cap.get("uid") and x.get("zona")==cap.get("zona")
                for x in declaracion.get("objetivos",())):
            return None
        publico=objetivos_publicos_capturados(g,v,m.objetivos,declaracion)
    return {"tipo":"habilidad_publica","asiento":m.controlador,
            "motivo_publico":"dano_combate_fuente_visible_barajada_como_coste",
            "nombre":"COCHERO DE SOMBRAS","edicion":"dracula","numero":"1040","modo":modo,
            "coste_publico":{"accion":"barajar_fuente","n":1,"oro":0},
            "objetivos_publicos":publico}


def _bayou_autocoste_publico(g,v,m,c):
    """Fuentes y blancos declarados ya publicos aunque Bayou se Destruyo como coste."""
    if (c is None or m is not g._marco_ambito_actual()
            or m.tipo!="activada" or m.en_e or m.cancelada
            or m.clave!="activada:bayou_descartar_o_destruir_para_refuerzo"
            or impresion(g,c)!=("dracula","1188") or c.zona is not Z.CEMENTERIO
            or c.uid not in v.por_uid or c.identidad_copia==m.identidad):
        return None
    p=g.elecciones[0] if g.elecciones else None
    if p is None or p.tipo.value!="respuesta" or p.marco!=m.id:
        return None
    f=[e for e in g.eventos_publicos()
       if e.get("carta")==c.uid and e.get("turno")==g.state.turno
       and e.get("tipo") in {"mover","habilidad_activada","objetivos_declarados"}]
    if len(f)<2:
        return None
    cab=next((i for i in range(len(f)-1,-1,-1) if f[i].get("tipo")=="habilidad_activada"),-1)
    if cab < 1 or len(f)>cab+2:
        return None
    pago,decl=f[cab-1:cab+1]
    if (pago.get("tipo")!="mover" or pago.get("razon")!="coste_destruir"
            or pago.get("de")!=Z.LINEA_APOYO.value or pago.get("a")!=Z.CEMENTERIO.value
            or pago.get("controlador_previo")!=m.controlador or pago.get("identidad_publica") is not True
            or decl.get("jugador")!=m.controlador or decl.get("clave")!=m.clave
            or decl.get("opcion")!="destruye" or not pago["tick"]<decl["tick"]):
        return None
    ev=f[cab+1] if cab+1<len(f) else {}
    if m.objetivos and (ev.get("tipo")!="objetivos_declarados" or ev.get("clave")!=m.clave
            or ev.get("tipo_habilidad")!=m.tipo or ev.get("jugador")!=m.controlador
            or not decl["tick"]<ev["tick"]):
        return None
    return {"tipo":"habilidad_publica","asiento":m.controlador,"fuente":v.por_uid[c.uid],
            "nombre":"Bayou St. John","edicion":"dracula","numero":"1188",
            "motivo_publico":"activada","modo":"bayou_refuerzo_destruye",
            "objetivos_publicos":objetivos_publicos_capturados(g,v,m.objetivos,ev),
            "coste_publico":{"accion":"destruir_esta_carta","oro":0}}


def _hem_hem_subir_publico_c14(g,v,m,c):
    """La declaración y el coste eran públicos; la Mano actual no lo es."""
    if (c is None or c.def_id<0 or impresion(g,c)!=("dracula","1145")
            or c.zona is not Z.MANO or c.owner!=m.controlador
            or c.uid!=m.fuente or c.identidad_copia==m.identidad
            or m is not g._marco_ambito_actual() or g._marco_por_id(m.id) is not m
            or m.tipo!="activada" or m.en_e or m.ejecutada or m.cancelada
            or m.clave!="activada:hem_hem_real_subir_para_robar_y_fuerza"
            or len(m.objetivos)!=1 or m.objetivos[0].get("ref")!="aliado"):
        return None
    p=g.elecciones[0] if g.elecciones else None
    if p is None or p.tipo.value!="respuesta" or p.marco!=m.id:
        return None
    # No inferir el coste de la zona actual ni de una copia del mismo nombre.
    # Encadenar exclusivamente eventos públicos por UID, turno y marco activo.
    f=[e for e in g.eventos_publicos()
       if e.get("carta")==c.uid and e.get("turno")==g.state.turno
       and e.get("tipo") in {"mover","convertir","habilidad_activada","objetivos_declarados"}]
    if len(f)<3:
        return None
    pago,decl,obj=f[-3:]
    if (pago.get("tipo")!="mover" or pago.get("razon")!="coste_subir"
            or pago.get("de") not in (Z.RESERVA_ORO.value,Z.ORO_PAGADO.value)
            or pago.get("a")!=Z.MANO.value or pago.get("identidad_publica") is not True
            or pago.get("controlador_previo")!=m.controlador
            or pago.get("jugador")!=m.controlador
            or decl.get("tipo")!="habilidad_activada" or decl.get("clave")!=m.clave
            or decl.get("jugador")!=m.controlador or decl.get("suprimida")
            or not isinstance(decl.get("nombre"),str)
            or decl["nombre"].casefold()!="hem hem real"
            or obj.get("tipo")!="objetivos_declarados" or obj.get("clave")!=m.clave
            or obj.get("tipo_habilidad")!="activada" or obj.get("jugador")!=m.controlador
            or not pago.get("tick",0)<decl.get("tick",0)<obj.get("tick",0)):
        return None
    cap=m.objetivos[0]
    if obj.get("objetivos")!=[{"ref":"aliado","uid":cap.get("uid"),"zona":cap.get("zona")}]:
        return None
    # Nunca emitir fuente=v.por_uid[c.uid] incluso si el dueño observa.
    # El blanco solo es referenciable si sigue siendo la captura pública vigente.
    return {"tipo":"habilidad_publica","motivo_publico":"activada",
            "asiento":m.controlador,"nombre":decl["nombre"],"edicion":"dracula","numero":"1145",
            "efecto_publico":"hem_hem_subir_robar_y_fuerza",
            "coste_publico":{"accion":"subir_esta_carta","origen_publicado":pago["de"],"oro_base":0},
            "objetivos_publicos":objetivos_publicos_capturados(g,v,m.objetivos,obj)}


def _reina_ana_salida_publica_declarada(g,v,m,c):
    """Known public source left play: name only, no hidden source handle."""
    if (c is None or impresion(g,c)!=("dracula","1061")
            or m.tipo!="disparada" or m.en_e or m.cancelada
            or m is not g._marco_ambito_actual()
            or m.clave!="salida:reina_ana_roba_baraja_sin_dano"
            or c.uid!=m.fuente or c.identidad_copia!=m.identidad
            or c.zona not in (Z.MANO,Z.CASTILLO)):
        return None
    ev=g.eventos_publicos()
    mi=next((i for i in range(len(ev)-1,-1,-1)
             if ev[i].get("tipo")=="mover" and ev[i].get("carta")==c.uid),None)
    if mi is None:
        return None
    mov=ev[mi]
    if (mov.get("turno")!=g.state.turno or mov.get("identidad_publica") is not True
            or mov.get("controlador_previo")!=m.controlador
            or mov.get("de") not in (Z.LINEA_DEFENSA.value,Z.LINEA_ATAQUE.value)
            or mov.get("a")!=c.zona.value or not mov.get("razon")
            or mov.get("def_id")!=c.def_id or mov.get("nombre")!="REINA ANA"):
        return None
    tareas=[(idx,x) for idx,x in enumerate(ev[mi+1:],mi+1)
            if x.get("tipo")=="salida_dispara" and x.get("carta")==c.uid
            and x.get("turno")==g.state.turno and not x.get("suprimida")
            and x.get("controlador_previo")==m.controlador
            and x.get("jugador") in (m.controlador,c.owner)
            and x.get("nombre")==mov["nombre"] and m.clave in x.get("habilidades",())
            and x.get("motivo_salida")==mov["razon"]]
    if len(tareas)!=1:
        return None
    i,tarea=tareas[0]
    if tarea.get("tick",0)<=mov.get("tick",0) or len(m.objetivos)!=1:
        return None
    cap=m.objetivos[0]
    if cap.get("ref")!="aliado" or type(cap.get("uid")) is not int:
        return None
    declaradas=[x for x in ev[i+1:] if x.get("tipo")=="objetivos_declarados"
                and x.get("carta")==c.uid and x.get("clave")==m.clave
                and x.get("turno")==g.state.turno and x.get("jugador")==m.controlador
                and x.get("tipo_habilidad")=="disparada"]
    if (len(declaradas)!=1 or declaradas[0].get("tick",0)<=tarea.get("tick",0)
            or declaradas[0].get("objetivos")!=[{"ref":"aliado","uid":cap["uid"],"zona":cap.get("zona")}]):
        return None
    # The earlier public event proves the name, not a pointer to the
    # current hidden copy. Expired public targets are omitted, never replaced.
    return {"tipo":"habilidad_publica","asiento":m.controlador,
            "nombre":tarea["nombre"],"edicion":"dracula","numero":"1061",
            "motivo_publico":"salida_del_juego",
            "objetivos_publicos":objetivos_publicos_capturados(g,v,m.objetivos,declaradas[0])}


def _compendium_cementerio_pagado(g,v,m,c):
    """Exact public start-of-own-Vigilia task, both cost paths."""
    clave="comienzo_vigilia:compendium_desterrar_otra_y_subir"
    if (c is None or impresion(g,c)!=("dracula","1132") or m.tipo!="disparada"
            or m.en_e or m.cancelada or m is not g._marco_ambito_actual()
            or m.clave!=clave or m.objetivos or c.uid!=m.fuente
            or c.owner!=m.controlador or c.zona is not Z.CEMENTERIO
            or c.identidad_copia!=m.identidad or c.uid not in v.por_uid
            or g.state.turno_de!=m.controlador or g.state.tp.name!="PONER_ORO"):
        return None
    ev=[x for x in g.eventos_publicos()
        if x.get("turno")==g.state.turno and x.get("jugador")==m.controlador]
    inicio=next((i for i in range(len(ev)-1,-1,-1)
                 if ev[i].get("tipo")=="comienzo_vigilia_dispara"
                 and ev[i].get("carta")==c.uid and clave in ev[i].get("habilidades",())
                 and not ev[i].get("suprimida")),None)
    if inicio is None:
        return None
    efectos=[(i,x) for i,x in enumerate(ev[inicio+1:],inicio+1)
             if x.get("tipo")=="comienzo_vigilia_efecto"
             and x.get("carta")==c.uid and x.get("clave")==clave]
    if len(efectos)!=1:
        return None
    ie,efecto=efectos[0]
    hechos=efecto.get("hechos") or []
    cobros=[(i,x) for i,x in enumerate(ev[inicio+1:],inicio+1)
            if x.get("tipo")=="coste_accion" and x.get("accion")=="desterrar"
            and x.get("n")==1 and x.get("oro")==0
            and isinstance(x.get("cartas"),list) and len(x["cartas"])==1
            and type(x["cartas"][0]) is int and x["cartas"][0]!=c.uid]
    if len(cobros)!=1:
        return None
    ip,pago=cobros[0]
    uid=pago["cartas"][0]
    constancias=[h.get("pago_coste_disparador") for h in hechos if isinstance(h,dict)
                 and "pago_coste_disparador" in h]
    # One payable card is auto-paid BEFORE effect summary; a selected cost
    # suspends the initial effect and is then paid in its exact continuation.
    auto=ip<ie and constancias==[{"cartas":[uid],"oro":0}]
    elegido=(ie<ip and constancias==["pendiente_descartar"]
             and ip==ie+1)
    if not (auto or elegido):
        return None
    movimiento=next((x for x in reversed(ev)
                     if x.get("tipo")=="mover" and x.get("carta")==uid),None)
    if (movimiento is None or movimiento.get("tick",0)<=pago.get("tick",0)
            or movimiento.get("identidad_publica") is not True
            or movimiento.get("razon")!="coste_desterrar"
            or movimiento.get("de")!=Z.CEMENTERIO.value
            or movimiento.get("a")!=Z.DESTIERRO.value
            or movimiento.get("dueno")!=m.controlador):
        return None
    pagada=g._buscar_instancia(uid)
    if (pagada is None or pagada.zona is not Z.DESTIERRO
            or pagada.owner!=m.controlador or uid not in v.por_uid):
        return None
    return {"tipo":"habilidad_publica","asiento":m.controlador,
            "nombre":g.db.get(c.def_id).nombre,"edicion":"dracula","numero":"1132",
            "fuente":v.por_uid[c.uid],"motivo_publico":"comienzo_vigilia_propia",
            "modo":"compendium_recuperar_fuente_a_mano","objetivos_publicos":[],
            "coste_publico_pagado":{"accion":"desterrar","cartas":[v.por_uid[uid]],"oro":0}}


def _espada_juicio_desterrada_c20(g,v,m,c):
    """Modo y blanco públicos del coste exacto ya pagado desde Cementerio."""
    if (c is None or c.def_id<0 or impresion(g,c)!=("dracula","1225")
            or c.owner!=m.controlador or c.uid!=m.fuente or c.zona is not Z.DESTIERRO
            or c.uid not in v.por_uid or m is not g._marco_ambito_actual()
            or g._marco_por_id(m.id) is not m or m.tipo!="activada"
            or m.en_e or m.ejecutada or m.cancelada
            or m.clave!="activada:espada_juicio_desterrarla_gana_o_pierde"
            or len(m.objetivos)!=1 or m.objetivos[0].get("ref")!="aliado"):
        return None
    p=g.elecciones[0] if g.elecciones else None
    if p is None or p.tipo.value!="respuesta" or p.marco!=m.id:
        return None
    f=[e for e in g.eventos_publicos()
       if e.get("carta")==c.uid and e.get("turno")==g.state.turno
       and e.get("tipo") in {"mover","convertir","habilidad_activada","objetivos_declarados"}]
    if len(f)<3:
        return None
    pago,decl,obj=f[-3:]
    mode=decl.get("opcion")
    if (pago.get("tipo")!="mover" or pago.get("razon")!="coste_desterrar"
            or pago.get("de")!=Z.CEMENTERIO.value or pago.get("a")!=Z.DESTIERRO.value
            or pago.get("identidad_publica") is not True or pago.get("dueno")!=m.controlador
            or decl.get("tipo")!="habilidad_activada" or decl.get("clave")!=m.clave
            or decl.get("jugador")!=m.controlador or decl.get("suprimida")
            or mode not in ("gana","pierde") or not isinstance(decl.get("nombre"),str)
            or decl["nombre"].casefold()!="espada del juicio"
            or obj.get("tipo")!="objetivos_declarados" or obj.get("clave")!=m.clave
            or obj.get("tipo_habilidad")!="activada" or obj.get("jugador")!=m.controlador
            or not pago.get("tick",0)<decl.get("tick",0)<obj.get("tick",0)):
        return None
    cap=m.objetivos[0]
    if obj.get("objetivos")!=[{"ref":"aliado","uid":cap.get("uid"),"zona":cap.get("zona")}]:
        return None
    return {"tipo":"habilidad_publica","motivo_publico":"activada","asiento":m.controlador,
            "fuente":v.por_uid[c.uid],"zona_fuente":Z.DESTIERRO.value,
            "nombre":decl["nombre"],"edicion":"dracula","numero":"1225","modo":mode,
            "coste_publico":{"accion":"desterrar_fuente","oro":0},
            "efecto_publico":{"fuerza":2 if mode=="gana" else -2,"duracion":"permanente"},
            "objetivos_publicos":objetivos_publicos_capturados(g,v,m.objetivos,obj)}


def _abraham_prevenir_publica_pagada(g,v,m,c):
    """Public name of #1041 paid by shuffling itself; never current Castle ref."""
    from myl.engine.marcos import MarcoJugada,MarcoHabilidad
    from myl.engine.cards import CardType
    clave="activada:abraham_barajar_para_prevenir"
    if (c is None or impresion(g,c)!=("dracula","1041") or m.tipo!="activada"
            or m.en_e or m.cancelada or m is not g._marco_ambito_actual()
            or m.clave!=clave or c.uid!=m.fuente or c.zona is not Z.CASTILLO
            or c.uid in v.por_uid or len(m.objetivos)!=1):
        return None
    cap=m.objetivos[0]
    if (type(cap) is not dict or cap.get("ref")!="objeto"
            or type(cap.get("uid")) is not int or cap["uid"]==m.fuente
            or cap.get("controlador_en_A")!=m.controlador
            or cap.get("zona") not in (Z.LINEA_DEFENSA.value,Z.LINEA_ATAQUE.value)
            or type(cap.get("marco")) is not int or cap["marco"]!=m.responde_a):
        return None
    padre=g._marco_por_id(cap["marco"])
    if (not isinstance(padre,(MarcoJugada,MarcoHabilidad)) or padre is m or padre.en_e
            or getattr(padre,"anulada",False) or getattr(padre,"cancelada",False)):
        return None
    ev=g.eventos_publicos()
    act=next((i for i in range(len(ev)-1,-1,-1)
              if ev[i].get("tipo")=="habilidad_activada" and ev[i].get("carta")==m.fuente
              and ev[i].get("clave")==clave and ev[i].get("jugador")==m.controlador
              and ev[i].get("turno")==g.state.turno),None)
    if act is None:
        return None
    ip=next((i for i in range(act-1,-1,-1)
             if ev[i].get("tipo")=="coste_accion"),None)
    if ip is None:
        return None
    pago=ev[ip]
    if (pago.get("accion")!="barajar" or pago.get("cartas")!=[m.fuente]
            or pago.get("n")!=1 or pago.get("oro")!=0
            or pago.get("jugador")!=m.controlador or pago.get("turno")!=g.state.turno):
        return None
    moves=[q for q in ev[ip+1:act] if q.get("tipo")=="mover" and q.get("carta")==m.fuente
           and q.get("identidad_publica") is True and q.get("def_id")==c.def_id
           and q.get("controlador_previo")==m.controlador and q.get("turno")==g.state.turno
           and q.get("razon")=="coste_barajar"
           and q.get("de") in (Z.LINEA_DEFENSA.value,Z.LINEA_ATAQUE.value)
           and q.get("a")==Z.CASTILLO.value]
    if len(moves)!=1 or moves[0].get("nombre")!="ABRAHAM VAN HELSING":
        return None
    anuncios=[q for q in ev[act+1:] if q.get("tipo")=="objetivos_declarados"
              and q.get("turno")==g.state.turno and q.get("jugador")==m.controlador
              and q.get("carta")==m.fuente and q.get("clave")==clave
              and q.get("tipo_habilidad")=="activada"]
    if (len(anuncios)!=1 or anuncios[0].get("objetivos")!=
            [{"ref":"objeto","uid":cap["uid"],"zona":cap.get("zona")}]):
        return None
    refs=objetivos_publicos_capturados(g,v,m.objetivos,anuncios[0])
    # Never redirect a stale capture, even when the former UID comes back.
    obj=g._buscar_instancia(cap["uid"])
    if (obj is None or obj.controller!=m.controlador or not obj.zona.en_juego
            or g.state.tipo_efectivo(obj) is not CardType.ALIADO):
        refs=[]
    return {"tipo":"habilidad_publica","nombre":moves[0]["nombre"],"edicion":"dracula",
            "numero":"1041","asiento":m.controlador,"modo":"prevenir_salida_otro_aliado",
            "motivo_publico":"activada_fuente_visible_barajada_como_coste",
            "coste_publico_pagado":{"accion":"barajar","fuente_publica":moves[0]["nombre"],"n":1,"oro":0},
            "objetivos_publicos":refs,"objetivos_publicos_vencidos":1-len(refs)}


def _renfield_1012_desterrada_c37(g,v,m,c):
    """Current D and its own public self-payment; no history or private handles."""
    from myl.engine.cards import CardType
    k="activada:locura_renfield_pagar_desterrar_barajar_oro"
    if (c is None or impresion(g,c)!=("dracula","1012") or m.tipo!="activada"
            or m.clave!=k or c.uid!=m.fuente or c.owner!=m.controlador
            or c.zona is not Z.DESTIERRO or c.uid not in v.por_uid
            or m is not g._marco_ambito_actual() or g._marco_por_id(m.id) is not m
            or m.en_e or m.ejecutada or m.cancelada or m.responde_a is not None
            or len(m.objetivos)!=1 or m.objetivos[0].get("ref")!="renfield_oro_rival"):
        return None
    acto=g.elecciones[0] if g.elecciones else None
    if acto is None or acto.tipo.value!="respuesta" or acto.marco!=m.id:
        return None
    cap=m.objetivos[0]
    if cap.get("zona") not in (Z.RESERVA_ORO.value,Z.ORO_PAGADO.value):return None
    programa=m.programa_efecto
    if len(programa)!=1 or programa[0].get("v")!="barajar":return None
    ref=programa[0].get("params",{}).get("carta")
    if not isinstance(ref,dict) or ref.get("ref")!="renfield_oro_rival":return None
    # Generic composite-cost helper emits coste_pagado with carta=-1,
    # motive "coste". coste_accion then binds Oro and exact public source.
    ev=[q for q in g.eventos_publicos() if q.get("turno")==g.state.turno]
    actor=m.controlador
    inicio=next((i for i in range(len(ev)-1,-1,-1) if ev[i].get("tipo")=="habilidad_activada"
                and ev[i].get("carta")==c.uid and ev[i].get("clave")==k
                and ev[i].get("jugador")==actor and not ev[i].get("suprimida")),None)
    if inicio is None or ev[inicio].get("opcion") is not None:return None
    a=ev[inicio]
    if not isinstance(a.get("nombre"),str) or a["nombre"]!=g.db.get(c.def_id).nombre:return None
    ip=next((i for i in range(inicio-1,-1,-1) if ev[i].get("jugador")==actor
             and ev[i].get("tipo") in ("coste_accion","habilidad_activada")),None)
    if ip is None:return None
    pago=ev[ip]
    if (pago.get("tipo")!="coste_accion" or pago.get("accion")!="desterrar"
            or pago.get("cartas")!=[c.uid] or pago.get("n")!=1 or pago.get("oro")!=1):return None
    io=next((i for i in range(ip-1,-1,-1) if ev[i].get("jugador")==actor
             and ev[i].get("tipo") in ("coste_pagado","coste_accion","habilidad_activada")),None)
    if io is None:return None
    oro=ev[io]
    if (oro.get("tipo")!="coste_pagado" or oro.get("carta")!=-1 or oro.get("motivo")!="coste"
            or oro.get("coste")!=1):return None
    # Source identity is the PRE-cost snapshot. CEM->DEST creates a new
    # copy, so equality to m.identidad is not a legal requirement. The single
    # source movement after the exact cost event and no later movements are.
    moves=[(i,q) for i,q in enumerate(ev[ip+1:],ip+1)
           if q.get("carta")==c.uid and q.get("tipo") in ("mover","convertir")]
    if len(moves)!=1:return None
    im,mov=moves[0]
    if (not ip<im<inicio or mov.get("tipo")!="mover" or mov.get("razon")!="coste_desterrar"
            or mov.get("de")!=Z.CEMENTERIO.value or mov.get("a")!=Z.DESTIERRO.value
            or mov.get("identidad_publica") is not True or mov.get("def_id")!=c.def_id
            or mov.get("dueno")!=actor or mov.get("jugador")!=actor
            or mov.get("controlador_previo") not in (None,actor)):return None
    decls=[q for q in ev[inicio+1:] if q.get("tipo")=="objetivos_declarados"
           and q.get("carta")==c.uid and q.get("jugador")==actor
           and q.get("clave")==k and q.get("tipo_habilidad")=="activada"]
    if len(decls)!=1 or decls[0].get("objetivos")!=[
            {"ref":"renfield_oro_rival","uid":cap.get("uid"),"zona":cap.get("zona")}]:return None
    refs=objetivos_publicos_capturados(g,v,m.objetivos,decls[0])
    obj=g._buscar_instancia(cap.get("uid"))
    if (obj is None or obj.jugador_de_juego==actor or obj.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
            or g.state.tipo_efectivo(obj) is not CardType.ORO):refs=[]
    return {"tipo":"habilidad_publica","asiento":actor,"motivo_publico":"activada",
            "nombre":a["nombre"],"fuente":v.por_uid[c.uid],"zona_fuente":Z.DESTIERRO.value,
            "edicion":"dracula","numero":"1012","modo":"renfield_barajar_oro_rival",
            "coste_publico":{"accion":"desterrar_fuente","oro":1},
            "objetivos_publicos":refs,"objetivos_publicos_vencidos":1-len(refs)}


def _tenshi_1185_desterrado_c27(g,v,m,c):
    """Public paid source and declared target before the silence resolves."""
    k="activada:tenshi_desterrarlo_pierde_habilidad"
    if (c is None or impresion(g,c)!=("dracula","1185") or m.tipo!="activada"
            or m.clave!=k or c.uid!=m.fuente or c.owner!=m.controlador
            or c.zona is not Z.DESTIERRO or c.uid not in v.por_uid
            or m is not g._marco_ambito_actual() or g._marco_por_id(m.id) is not m
            or m.en_e or m.ejecutada or m.cancelada or len(m.objetivos)!=1
            or m.objetivos[0].get("ref")!="carta"):
        return None
    acto=g.elecciones[0] if g.elecciones else None
    if acto is None or acto.tipo.value!="respuesta" or acto.marco!=m.id:
        return None
    events=[e for e in g.eventos_publicos() if e.get("carta")==c.uid
            and e.get("turno")==g.state.turno and e.get("tipo") in
            {"mover","convertir","habilidad_activada","objetivos_declarados"}]
    if len(events)<3:
        return None
    pago,a,decl=events[-3:]
    cap=m.objetivos[0]
    if (pago.get("tipo")!="mover" or pago.get("razon")!="coste_desterrar"
            or pago.get("de")!=Z.CEMENTERIO.value or pago.get("a")!=Z.DESTIERRO.value
            or pago.get("identidad_publica") is not True or pago.get("dueno")!=m.controlador
            or a.get("tipo")!="habilidad_activada" or a.get("clave")!=k
            or a.get("jugador")!=m.controlador or a.get("suprimida")
            or not isinstance(a.get("nombre"),str) or a["nombre"].casefold()!="activar tenshi z"
            or decl.get("tipo")!="objetivos_declarados" or decl.get("clave")!=k
            or decl.get("tipo_habilidad")!="activada" or decl.get("jugador")!=m.controlador
            or decl.get("objetivos")!=[{"ref":"carta","uid":cap.get("uid"),"zona":cap.get("zona")}]
            or not pago.get("tick",0)<a.get("tick",0)<decl.get("tick",0)):
        return None
    return {"tipo":"habilidad_publica","asiento":m.controlador,"motivo_publico":"activada",
            "nombre":a["nombre"],"fuente":v.por_uid[c.uid],"zona_fuente":Z.DESTIERRO.value,
            "edicion":"dracula","numero":"1185",
            "coste_publico":{"accion":"desterrar_fuente","oro":0},
            "efecto_publico":{"pierde_habilidad":True,"duracion":"turno"},
            "objetivos_publicos":objetivos_publicos_capturados(g,v,m.objetivos,decl)}


def _espada_juicio_castillo_publico_c31(g,v,m,c):
    """Both printed triggers, current public source and already declared side."""
    claves={"etb:espada_juicio_destierra_y_roba":"etb_dispara",
            "comienzo_turno:espada_juicio_destierra_y_roba":"comienzo_turno_dispara"}
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e or m.cancelada
            or m.clave not in claves or impresion(g,c)!=("dracula","1225")
            or c.zona is not Z.LINEA_APOYO or c.identidad_copia!=m.identidad
            or c.jugador_de_juego!=m.controlador or c.uid not in v.por_uid):
        return None
    if not any(e.get("tipo")==claves[m.clave] and e.get("carta")==c.uid
               and e.get("jugador")==m.controlador and e.get("turno")==g.state.turno
               and not e.get("suprimida") and m.clave in e.get("habilidades",())
               for e in g.eventos_publicos()):
        return None
    pasos=g._pasos_previstos(m)
    if len(pasos)!=2 or pasos[0].get("v")!="desterrar" or pasos[1].get("v")!="robar":
        return None
    q=pasos[0].get("params") or {};qq=pasos[1].get("params") or {}
    if q.get("n")!=3 or q.get("zonas")!=["tope_castillo"] or q.get("a") not in {"controlador","rival"} or qq.get("n")!=1:
        return None
    propio=q["a"]=="controlador"
    ficha=g.db.get(c.def_id)
    return {"tipo":"habilidad_publica","asiento":m.controlador,"fuente":v.por_uid[c.uid],
            "nombre":ficha.nombre,"numero":"1225","edicion":"dracula","texto_impreso":texto_impreso_efectivo(g,ficha),
            "motivo_publico":"entrada_en_juego" if m.clave.startswith("etb:") else "agrupacion",
            "modo":"castillo_propio" if propio else "castillo_oponente",
            "castillo_asiento":m.controlador if propio else 1-m.controlador,"objetivos_publicos":[]}


def _carruaje_final_publico_c66(g,v,m,c):
    k="fase_final:carruaje_oponente_bota_o_barajas"
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e or m.cancelada
            or m.clave!=k or g.state.turno_de==m.controlador
            or impresion(g,c)!=("dracula","1013") or c.zona not in _PUBLICAS
            or c.identidad_copia!=m.identidad or c.uid not in v.por_uid):
        return None
    # Source/copy is still public; do not require a particular portador.
    # If source changed copy, prefer generic safe DTO rather than expose a
    # new handle. A cancelled frame is not an active response context.
    evs=g.eventos_publicos()
    inicio=next((i for i in range(len(evs)-1,-1,-1) if evs[i].get("tipo")=="fase_final_dispara"
               and evs[i].get("carta")==c.uid and evs[i].get("turno")==g.state.turno
               and evs[i].get("jugador")==m.controlador and not evs[i].get("suprimida")
               and k in evs[i].get("habilidades",())),None)
    if inicio is None:return None
    pasos=g._pasos_previstos(m)
    if len(pasos)!=1:return None
    p=pasos[0];q=p.get("params") or {}
    if p.get("v")=="botar" and q=={"n":2,"a":"rival"} and not m.objetivos:
        modo="bota"
    elif p.get("v")=="barajar" and isinstance(q.get("carta"),dict) and q["carta"].get("ref")=="carruaje_baraja_final":
        modo="baraja"
        if len(m.objetivos)>2 or any(o.get("ref")!="carruaje_baraja_final" or o.get("zona")!=Z.CEMENTERIO.value or o.get("dueno")!=m.controlador for o in m.objetivos):return None
    else:return None
    decl=next((e for e in reversed(evs[inicio:]) if e.get("tipo")=="objetivos_declarados" and e.get("carta")==c.uid and e.get("clave")==k and e.get("turno")==g.state.turno and e.get("jugador")==m.controlador),{})
    if m.objetivos and not decl:return None
    ficha=g.db.get(c.def_id)
    return {"tipo":"habilidad_publica","asiento":m.controlador,"fuente":v.por_uid[c.uid],
            "nombre":ficha.nombre,"numero":"1013","edicion":"dracula","texto_impreso":texto_impreso_efectivo(g,ficha),
            "motivo_publico":"fase_final","modo":modo,"objetivos_publicos":objetivos_publicos_capturados(g,v,m.objetivos,decl)}


def _libertadores_autodestierro_publico(g,v,m,c):
    """Solo dos activaciones cuyo coste hace pública su propia fuente.

    Pablo revela únicamente la fuente desterrada, nunca el modo ni el
    candidato de Mano. Vicente puede añadir el nombre de la única carta
    que consta como Mostrada públicamente en el pago de ESTE marco.
    """
    clave_v="activada:vicente_desterrarse_mostrar_aliado_bota"
    clave_p="activada:pablo_pincheira_desterrar_jugar_aliado"
    if (c is None or m.tipo!="activada" or m.clave not in (clave_v,clave_p)
            or m.en_e or m.cancelada or m.ejecutada
            or m is not g._marco_ambito_actual() or g._marco_por_id(m.id) is not m
            or c.uid!=m.fuente or c.zona is not Z.DESTIERRO or c.uid not in v.por_uid
            or (m.clave==clave_v and impresion(g,c)!=("libertadores","2143"))
            or (m.clave==clave_p and impresion(g,c)!=("libertadores","2142"))):
        return None
    p=g.elecciones[0] if g.elecciones else None
    if (p is None or p.tipo.value!="respuesta" or p.marco!=m.id
            or p.jugador!=g.quien_decide()):
        return None
    ev=list(g.eventos_publicos())
    actor=m.controlador
    inicio=next((i for i in range(len(ev)-1,-1,-1)
        if ev[i].get("tipo")=="habilidad_activada" and ev[i].get("carta")==c.uid
        and ev[i].get("jugador")==actor and ev[i].get("clave")==m.clave
        and ev[i].get("turno")==g.state.turno and not ev[i].get("suprimida")),None)
    if inicio is None:
        return None
    mov_i=next((i for i in range(len(ev)-1,-1,-1)
        if ev[i].get("tipo")=="mover" and ev[i].get("carta")==c.uid),None)
    if mov_i is None or mov_i>=inicio:
        return None
    mov=ev[mov_i]
    if (mov.get("razon")!="coste_desterrar" or mov.get("identidad_publica") is not True
            or mov.get("dueno")!=c.owner or mov.get("turno")!=g.state.turno
            or mov.get("a")!=Z.DESTIERRO.value
            or mov.get("tick",0)>=ev[inicio].get("tick",0)):
        return None
    if m.clave==clave_p:
        if (mov.get("de")!=Z.MANO.value or mov.get("dueno")!=actor
                or mov.get("jugador")!=actor or mov.get("controlador_previo") is not None):
            return None
    elif (mov.get("de") not in (Z.LINEA_DEFENSA.value,Z.LINEA_ATAQUE.value)
            or mov.get("controlador_previo")!=actor):
        return None
    # El recibo de destierro une la transición al coste de la activación.
    cobro_i=next((i for i in range(mov_i-1,max(-1,mov_i-5),-1)
        if ev[i].get("tipo")=="coste_accion" and ev[i].get("accion")=="desterrar"
        and ev[i].get("n")==1 and ev[i].get("cartas")==[c.uid]
        and ev[i].get("jugador")==actor and ev[i].get("turno")==g.state.turno),None)
    if cobro_i is None:
        return None
    coste={"desterrar_fuente":True}
    if m.clave==clave_v:
        # No mirar la Mano. Solo incluir el nombre ya mostrado por el
        # propio controlador, ligado al coste contiguo de este marco.
        muestra_pago=next((i for i in range(inicio-1,max(-1,inicio-12),-1)
            if ev[i].get("tipo")=="coste_accion" and ev[i].get("accion")=="mostrar"
            and ev[i].get("jugador")==actor and ev[i].get("turno")==g.state.turno),None)
        if muestra_pago is not None and muestra_pago>=1:
            pago=ev[muestra_pago]; muestra=ev[muestra_pago-1]
            uids=pago.get("cartas") or ()
            juntos=(muestra_pago+1==cobro_i or muestra_pago>mov_i)
            # Ambos costes consecutivos, sin declaración de otra jugada/
            # habilidad ni otro movimiento de pago entre ellos.
            intermedios=ev[min(cobro_i,muestra_pago-1):inicio]
            if (juntos and not any(e.get("tipo") in {"habilidad_activada","jugada_declarada"}
                    for e in intermedios) and pago.get("n")==1 and len(uids)==1
                    and type(uids[0]) is int and uids[0]!=c.uid
                    and muestra.get("tipo")=="mostrar_carta" and muestra.get("uid")==uids[0]
                    and muestra.get("jugador")==actor and muestra.get("turno")==g.state.turno
                    and muestra.get("motivo")=="coste_mostrar"
                    and muestra.get("publica") is True and muestra.get("destinatarios")==[0,1]
                    and muestra.get("zona_origen")==Z.MANO.value
                    and isinstance(muestra.get("nombre"),str)):
                coste["mostrar_desde_mano"]=muestra["nombre"]
    d=g.db.get(c.def_id)
    return {"tipo":"habilidad_publica","asiento":actor,"motivo_publico":"activada",
            "fuente":v.por_uid[c.uid],"edicion":"libertadores","numero":str(d.numero),
            "nombre":d.nombre,"zona_fuente":Z.DESTIERRO.value,
            "texto_impreso":texto_impreso_efectivo(g,d)[:680],"coste_publico":coste,
            "objetivos_publicos":[]}


def _ciudad_lib_salida_prestada(g,v,m,c):
    """Previous controller's public outgoing Tótem, not its owner's private data."""
    clave="salida:cesares_baraja_y_roba"
    if (c is None or impresion(g,c) not in {("libertadores","2013"),("titanes","4299")}
            or m.tipo!="disparada" or m.clave!=clave or m.en_e or m.cancelada or m.ejecutada
            or m is not g._marco_ambito_actual() or g._marco_por_id(m.id) is not m
            or c.uid!=m.fuente or c.zona is not Z.CEMENTERIO or c.uid not in v.por_uid
            or c.owner==m.controlador):
        return None
    p=g.elecciones[0] if g.elecciones else None
    if p is None or p.tipo.value!="respuesta" or p.marco!=m.id or p.jugador!=g.quien_decide():
        return None
    ev=g.eventos_publicos(); actor=m.controlador
    mi=next((i for i in range(len(ev)-1,-1,-1)
             if ev[i].get("tipo")=="mover" and ev[i].get("carta")==c.uid),None)
    if mi is None:return None
    mov=ev[mi]
    if (mov.get("turno")!=g.state.turno or mov.get("identidad_publica") is not True
            or mov.get("controlador_previo")!=actor
            or mov.get("de")!=Z.LINEA_APOYO.value or mov.get("a")!=Z.CEMENTERIO.value
            or mov.get("def_id")!=c.def_id or not mov.get("razon")):
        return None
    tareas=[(i,x) for i,x in enumerate(ev[mi+1:],mi+1)
            if x.get("tipo")=="salida_dispara" and x.get("carta")==c.uid
            and x.get("turno")==g.state.turno and not x.get("suprimida")
            and x.get("controlador_previo")==actor and x.get("jugador") in (actor,c.owner)
            and x.get("nombre")==mov.get("nombre")
            and (x.get("habilidad")==clave or clave in x.get("habilidades",()))
            and x.get("motivo_salida")==mov["razon"]]
    if len(tareas)!=1:return None
    i,tarea=tareas[0]
    if tarea.get("tick",0)<=mov.get("tick",0):return None
    caps=m.objetivos
    if len(caps)>1 or any(x.get("ref")!="cesares_barajar" or type(x.get("uid")) is not int for x in caps):
        return None
    ds=[x for x in ev[i+1:] if x.get("tipo")=="objetivos_declarados"
        and x.get("carta")==c.uid and x.get("clave")==clave and x.get("turno")==g.state.turno
        and x.get("jugador")==actor and x.get("tipo_habilidad")=="disparada"]
    decl=ds[0] if len(ds)==1 else {}
    if caps and (not decl or decl.get("tick",0)<=tarea.get("tick",0)
            or decl.get("objetivos")!=[{"ref":"cesares_barajar","uid":caps[0]["uid"],"zona":caps[0].get("zona")}]):return None
    if len(ds)>1:return None
    visible=objetivos_publicos_capturados(g,v,caps,decl)
    return {"tipo":"habilidad_publica","asiento":actor,"fuente":v.por_uid[c.uid],
            "nombre":tarea["nombre"],"edicion":impresion(g,c)[0],"numero":impresion(g,c)[1],
            "motivo_publico":"salida_del_juego","zona_fuente":Z.CEMENTERIO.value,
            "objetivos_publicos":visible,"objetivos_publicos_vencidos":len(caps)-len(visible)}


def _chupilca_lib_coste_publico(g,v,m,c):
    """#2189: fuente pagada públicamente y objetivos ya declarados, nunca rekonstruiros."""
    clave="activada:chupilca_desterrarlo_dos_aliados_mas2"
    if (c is None or impresion(g,c)!=("libertadores","2189")
            or m.tipo!="activada" or m.clave!=clave or m.en_e or m.cancelada or m.ejecutada
            or m is not g._marco_ambito_actual() or g._marco_por_id(m.id) is not m
            or c.uid!=m.fuente or c.zona is not Z.DESTIERRO or c.uid not in v.por_uid):
        return None
    p=g.elecciones[0] if g.elecciones else None
    if (p is None or p.tipo.value!="respuesta" or p.marco!=m.id
            or p.jugador!=g.quien_decide()):
        return None
    actor=m.controlador
    ev=g.eventos_publicos()
    inicio=next((i for i in range(len(ev)-1,-1,-1)
        if ev[i].get("tipo")=="habilidad_activada" and ev[i].get("carta")==c.uid
        and ev[i].get("clave")==clave and ev[i].get("jugador")==actor
        and ev[i].get("turno")==g.state.turno and not ev[i].get("suprimida")),None)
    mov_i=next((i for i in range(len(ev)-1,-1,-1)
        if ev[i].get("tipo")=="mover" and ev[i].get("carta")==c.uid),None)
    if inicio is None or mov_i is None or mov_i>=inicio:return None
    mov=ev[mov_i]
    if (mov.get("razon")!="coste_desterrar" or mov.get("identidad_publica") is not True
            or mov.get("de")!=Z.RESERVA_ORO.value or mov.get("a")!=Z.DESTIERRO.value
            or mov.get("controlador_previo")!=actor or mov.get("dueno")!=c.owner
            or mov.get("turno")!=g.state.turno or mov.get("tick",0)>=ev[inicio].get("tick",0)):
        return None
    cobro_i=next((i for i in range(mov_i-1,max(-1,mov_i-5),-1)
        if ev[i].get("tipo")=="coste_accion" and ev[i].get("accion")=="desterrar"
        and ev[i].get("n")==1 and ev[i].get("cartas")==[c.uid]
        and ev[i].get("jugador")==actor and ev[i].get("turno")==g.state.turno),None)
    if cobro_i is None:return None
    if any(e.get("tipo") in {"habilidad_activada","jugada_declarada"} for e in ev[cobro_i:inicio]):
        return None
    caps=m.objetivos
    if (len(caps)>2 or any(x.get("ref")!="aliados" or type(x.get("uid")) is not int for x in caps)
            or len({x["uid"] for x in caps})!=len(caps)):
        return None
    decl=next((x for x in ev[inicio+1:] if x.get("tipo")=="objetivos_declarados"
                and x.get("carta")==c.uid and x.get("clave")==clave and x.get("jugador")==actor
                and x.get("turno")==g.state.turno and x.get("tipo_habilidad")=="activada"),{})
    if caps and not decl:return None
    publico=objetivos_publicos_capturados(g,v,caps,decl)
    d=g.db.get(c.def_id)
    return {"tipo":"habilidad_publica","asiento":actor,"fuente":v.por_uid[c.uid],
            "edicion":"libertadores","numero":str(d.numero),"nombre":d.nombre,
            "motivo_publico":"activada","zona_fuente":Z.DESTIERRO.value,
            "texto_impreso":texto_impreso_efectivo(g,d)[:680],"coste_publico":{"desterrar_fuente":True},
            "objetivos_publicos":publico,"objetivos_publicos_vencidos":len(caps)-len(publico)}


def _primer_escudo_coste_mostrado(g,v,m,c):
    """Describe only the two publicly shown names of this exact paid D."""
    clave="activada:primer_escudo_convertir_pagar_mostrar_anular"
    if (c is None or m.tipo!="activada" or m.clave!=clave
            or impresion(g,c)!=("libertadores","2207")
            or c.uid!=m.fuente or c.uid not in v.por_uid or not c.conversion
            or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
            or c.jugador_de_juego!=m.controlador
            or m.en_e or m.cancelada or m.ejecutada
            or m is not g._marco_ambito_actual() or g._marco_por_id(m.id) is not m):
        return None
    p=g.elecciones[0] if g.elecciones else None
    if (p is None or p.tipo.value!="respuesta" or p.marco!=m.id
            or p.jugador!=g.quien_decide()):
        return None
    ev=g.eventos_publicos()
    actor=m.controlador
    i=next((i for i in range(len(ev)-1,-1,-1)
            if ev[i].get("tipo")=="habilidad_activada"
            and ev[i].get("carta")==c.uid and ev[i].get("clave")==clave
            and ev[i].get("jugador")==actor and ev[i].get("turno")==g.state.turno
            and not ev[i].get("suprimida")),None)
    if i is None or i<4:return None
    limite=next((k for k in range(i-1,-1,-1)
                 if ev[k].get("tipo") in {"habilidad_activada","jugada_declarada"}),-1)
    pagos=[(k,e) for k,e in enumerate(ev[limite+1:i],limite+1)
           if e.get("tipo")=="coste_accion" and e.get("jugador")==actor
           and e.get("turno")==g.state.turno]
    if len(pagos)<2:return None
    (conv_i,conv),(show_i,show)=pagos[-2:]
    if (conv.get("accion")!="convertir_oro_sin_habilidad" or conv.get("cartas")!=[c.uid]
            or conv.get("oro")!=1 or show.get("accion")!="mostrar"
            or show.get("n")!=2 or show_i<conv_i+3):
        return None
    uids=show.get("cartas",())
    if len(uids)!=2 or len(set(uids))!=2 or c.uid in uids:return None
    nombres=[]
    for uid,e in zip(uids,ev[show_i-2:show_i]):
        if (e.get("tipo")!="mostrar_carta" or e.get("uid")!=uid
                or e.get("jugador")!=actor or e.get("turno")!=g.state.turno
                or e.get("motivo")!="coste_mostrar" or e.get("publica") is not True
                or e.get("destinatarios")!=[0,1] or e.get("zona_origen")!=Z.MANO.value
                or not isinstance(e.get("nombre"),str)):
            return None
        nombres.append(e["nombre"])
    d=g.db.get(c.def_id)
    decl=next((e for e in ev[i+1:] if e.get("tipo")=="objetivos_declarados"
               and e.get("carta")==c.uid and e.get("clave")==clave
               and e.get("jugador")==actor and e.get("turno")==g.state.turno),{})
    return {"tipo":"habilidad_publica","asiento":actor,"motivo_publico":"activada",
            "fuente":v.por_uid[c.uid],"edicion":"libertadores","numero":"2207",
            "nombre":d.nombre,"texto_impreso":texto_impreso_efectivo(g,d)[:680],
            "coste_publico":{"convertir_fuente":True,"oro":1,"mostrar_desde_mano":nombres},
            "objetivos_publicos":objetivos_publicos_capturados(g,v,m.objetivos,decl)}

def habilidad_contexto_publico(g,v,marco):
    if not isinstance(marco,MarcoHabilidad):return None
    c=g._buscar_instancia(marco.fuente)
    contexto_rafael=(_ciudad_lib_salida_prestada(g,v,marco,c)
                     or _chupilca_lib_coste_publico(g,v,marco,c)
                     or _primer_escudo_coste_mostrado(g,v,marco,c)
                     or _libertadores_autodestierro_publico(g,v,marco,c)
                     or _carruaje_final_publico_c66(g,v,marco,c)
                     or _espada_juicio_castillo_publico_c31(g,v,marco,c)
                     or _abraham_prevenir_publica_pagada(g,v,marco,c)
                     or _compendium_cementerio_pagado(g,v,marco,c)
                     or _reina_ana_salida_publica_declarada(g,v,marco,c)
                     or _salida_f65_declarada(g,v,marco,c) or _reina_ana_movida_declarada(g,v,marco,c) or _lib_barajada_movida_declarada(g,v,marco,c) or _rafael_botar_coste_publico(g,marco,c) or _karnstein_destruido_publico(g,v,marco,c)
                     or _lanza_argenta_pagada_publica(g,v,marco,c)
                     or _sacrificio_solar_pagado_publico(g,v,marco,c)
                     or _hy_brasil_pago_publico_f69(g,v,marco,c)
                     or _poeta_desterrado_publico(g,v,marco,c)
                     or _mortaja_fondo_publico(g,v,marco,c)
                     or _urias_autopago_publico(g,v,marco,c)
                     or _cochero_dano_autopago_publico(g,v,marco,c)
                     or _bayou_autocoste_publico(g,v,marco,c)
                     or _espada_juicio_desterrada_c20(g,v,marco,c)
                     or _renfield_1012_desterrada_c37(g,v,marco,c)
                     or _tenshi_1185_desterrado_c27(g,v,marco,c)
                     or _hem_hem_subir_publico_c14(g,v,marco,c)
                     or _gorm_en_mano_declarado(g,v,marco,c)
                     or _titanes_pago_fuente_s36(g,v,marco,c))
    if contexto_rafael is not None:
        return contexto_rafael
    if c is None or c.def_id<0 or c.zona not in _PUBLICAS or c.uid not in v.por_uid:
        return None
    eventos=g.eventos_publicos()
    cabecera=None
    inicio=None
    for i in range(len(eventos)-1,-1,-1):
        e=eventos[i]
        if (e.get("carta")!=c.uid or e.get("jugador")!=marco.controlador
                or e.get("turno")!=g.state.turno or e.get("suprimida")):
            continue
        t=e.get("tipo")
        if marco.tipo=="activada" and t=="habilidad_activada" and e.get("clave")==marco.clave:
            cabecera="activada"; inicio=i; break
        if (marco.tipo=="disparada" and t=="dano_aliado_dispara"
                and marco.clave=="dano_aliado:urias_baraja_y_convierte"
                and impresion(g,c)==("dracula","1064")
                and (marco.clave==e.get("habilidad") or marco.clave in e.get("habilidades",()))):
            cabecera="daño_de_aliado"; inicio=i; break
        # #2064 observes declaration of exactly one attack, not its own attack.
        if (marco.tipo=="disparada" and t=="ataque_declarado_dispara"
                and marco.clave=="ataque_declarado:juan_jose_carrera_fuerza_y_destierro"
                and impresion(g,c)==("libertadores","2064")
                and c.zona in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
                and c.jugador_de_juego==marco.controlador
                and c.identidad_copia==marco.identidad
                and g.state.turno_de==marco.controlador and len(g.atacantes)==1
                and len(marco.objetivos)==1 and marco.objetivos[0].get("ref")=="aliado"
                and (marco.clave==e.get("habilidad") or marco.clave in e.get("habilidades",()))):
            cabecera="ataque_declarado"; inicio=i; break
        if (marco.tipo=="disparada" and t in _EVENTOS_DISPARO
                and (marco.clave==e.get("habilidad") or marco.clave in e.get("habilidades",()))):
            cabecera=_EVENTOS_DISPARO[t]; inicio=i; break
    if cabecera is None:
        return None
    if c.identidad_copia!=marco.identidad:
        # Única excepción: el Conde pagó desterrándose. Su copia original
        # no es interactuable, pero la fuente se declaró públicamente.
        ultimo=next((e for e in reversed(eventos)
                    if e.get("tipo")=="mover" and e.get("carta")==c.uid),{})
        imp=impresion(g,c)
        desde=("Mano","Cementerio")
        fuente_publica=((marco.clave==_CONDE and imp in {("onyria","3026"),("titanes","4271")})
            or (marco.clave=="activada:dracula_cancela_ataques"
                and imp in {("titanes","4056"),("titanes","4297")}
                and ultimo.get("de") in desde)
            or (marco.clave=="activada:maldicion_vudu_desterrarse_barajar_o_desterrar"
                and imp==("dracula","1232") and c.owner==marco.controlador
                and ultimo.get("de")==Z.CEMENTERIO.value))
        vlad_salida=(marco.tipo=="disparada"
            and imp in {("dracula","1006"),("dracula","1025")}
            and marco.clave==("salida_aliado:vlad_empalador_baraja_y_bota" if imp[1]=="1006"
                              else "salida_aliado:vlad_empalador_reimpresion_baraja_y_bota")
            and eventos[inicio].get("tipo")=="salida_aliado_dispara"
            and eventos[inicio].get("sale")==c.uid
            and c.zona in {Z.CEMENTERIO,Z.DESTIERRO}
            and ultimo.get("de") in {Z.LINEA_DEFENSA.value,Z.LINEA_ATAQUE.value,Z.LINEA_APOYO.value}
            and ultimo.get("a")==c.zona.value
            and ultimo.get("identidad_publica") is True
            and ultimo.get("controlador_previo")==marco.controlador
            and ultimo.get("turno")==g.state.turno
            and ultimo.get("tick",0)<eventos[inicio].get("tick",0))
        vudu_cementerio_pagado=(marco.clave=="activada:maldicion_vudu_desterrarse_barajar_o_desterrar"
            and imp==("dracula","1232") and c.owner==marco.controlador
            and ultimo.get("de")==Z.CEMENTERIO.value
            and ultimo.get("controlador_previo") is None
            and ultimo.get("dueno")==marco.controlador and ultimo.get("jugador")==marco.controlador)
        # Legión: paying its own Oro changes copy identity Reserve -> Paid.
        # The exact public payment predates the current activation; an unrelated
        # later movement cannot satisfy this check. Objectives are then filtered
        # by the existing announcement + current-copy test below.
        legion_pagada=(cabecera=="activada"
            and imp in {("onyria","3299"),("dracula","1138")}
            and marco.clave=="activada:legion_pagar_mover_oro"
            and marco is g._marco_ambito_actual()
            and g._marco_por_id(marco.id) is marco
            and not marco.en_e and not marco.cancelada and not marco.ejecutada
            and c.zona is Z.ORO_PAGADO and c.jugador_de_juego==marco.controlador
            and len(marco.objetivos)==1 and marco.objetivos[0].get("ref")=="legion_oro_rival_1138"
            and ultimo.get("de")==Z.RESERVA_ORO.value and ultimo.get("a")==Z.ORO_PAGADO.value
            and ultimo.get("razon")=="coste_pagar_fuente"
            and ultimo.get("controlador_previo")==marco.controlador
            and ultimo.get("identidad_publica") is True
            and ultimo.get("turno")==g.state.turno
            and ultimo.get("tick",0)<eventos[inicio].get("tick",0)
            and any(q.get("tipo")=="coste_accion" and q.get("accion")=="pagar"
                    and q.get("cartas")==[c.uid] and q.get("jugador")==marco.controlador
                    and q.get("turno")==g.state.turno and q.get("tick",0)<ultimo.get("tick",0)
                    for q in eventos[:inicio]))
        if not legion_pagada and not vlad_salida and not (cabecera=="activada" and fuente_publica and c.zona is Z.DESTIERRO
                and ultimo.get("razon")=="coste_desterrar"
                and (ultimo.get("controlador_previo")==marco.controlador or vudu_cementerio_pagado or (marco.clave=="activada:dracula_cancela_ataques" and c.owner==marco.controlador and ultimo.get("jugador")==marco.controlador))
                and ultimo.get("turno")==g.state.turno and ultimo.get("a")==Z.DESTIERRO.value
                and ultimo.get("identidad_publica") is True
                and ultimo.get("tick",0)<eventos[inicio].get("tick",0)):
            return None
    d=g.db.get(c.def_id)
    ed=g.db.ediciones.get(d.edicion_id) or {}
    # No publicar la lista interna de capturas. Solo objetivos declarados en un evento público
    # para esta habilidad; un objetivo válido puede estar ya en otra zona al observar.
    decl=next((e for e in eventos[inicio+1:] if e.get("tipo")=="objetivos_declarados"
               and e.get("carta")==c.uid and e.get("jugador")==marco.controlador
               and e.get("clave")==marco.clave and e.get("tipo_habilidad")==marco.tipo
               and e.get("turno")==g.state.turno),{})
    capturas=marco.objetivos
    if (not capturas and marco.tipo=="disparada" and marco.clave==_LUCY
            and impresion(g,c)==("dracula","1073")):
        capturas=_capturas_disparo_por_declaracion(g,c,marco,_LUCY)
    if (not capturas and marco.tipo=="disparada"
            and marco.clave=="etb:babel_silencia_y_baraja_suma_4"
            and impresion(g,c)==("ayd_vigilantes","252")):
        capturas=_capturas_disparo_por_declaracion(g,c,marco,marco.clave,"cartas")
    templo=(marco.tipo=="disparada" and marco.clave=="etb:templo_baraja_o_busca"
            and impresion(g,c)==("dracula","1105"))
    if templo and not capturas:
        capturas=_capturas_disparo_por_declaracion(g,c,marco,marco.clave,"cartas")
    if (not capturas and marco.tipo=="disparada"
            and marco.clave=="dano_aliado:urias_baraja_y_convierte"
            and impresion(g,c)==("dracula","1064")):
        capturas=[o for ref in ("urias_mesa","urias_cem")
                  for o in _capturas_disparo_por_declaracion(g,c,marco,marco.clave,ref)]
    rafael=(marco.tipo=="disparada" and marco.clave=="etb:rafael_baraja_o_roba"
            and impresion(g,c)==("ayd_vigilantes","3"))
    if rafael and not capturas:
        capturas=_capturas_disparo_por_declaracion(g,c,marco,marco.clave,"rafael_carta_en_juego")
    daga=(marco.tipo=="disparada" and marco.clave=="dano:daga_ritual_oro_o_busca"
          and impresion(g,c)==("dracula","1210"))
    if daga and not capturas:
        capturas=_capturas_disparo_por_declaracion(g,c,marco,marco.clave,"daga_oro_rival")
    publico=objetivos_publicos_capturados(g,v,capturas,decl)
    extra={}
    if (marco.tipo=="activada" and marco.clave=="activada:cthulhu_destierra_y_baraja_por_aliado"
            and impresion(g,c) in {("onyria","3009"),("onyria","3169")}
            and c.zona.en_juego and c.jugador_de_juego==marco.controlador
            and c.identidad_copia==marco.identidad
            and marco is g._marco_ambito_actual() and g._marco_por_id(marco.id) is marco
            and not marco.en_e and not marco.ejecutada and not marco.cancelada
            and cabecera=="activada"):
        p=g.elecciones[0] if g.elecciones else None
        modo=eventos[inicio].get("opcion")
        if (p is not None and p.tipo.value=="respuesta" and p.marco==marco.id
                and p.jugador==g.quien_decide() and modo in {
                    "castillo_propio__cem_propio","castillo_propio__cem_rival",
                    "castillo_rival__cem_propio","castillo_rival__cem_rival"}):
            ca,ce=modo.split("__")
            lado=ca.removeprefix("castillo_");lado_cem=ce.removeprefix("cem_")
            pasos=g._pasos_previstos(marco)
            ref="cthulhu_cem_"+lado_cem
            primero={"v":"desterrar","params":{"n":{'tipo': 'conteo', 'zona': 'en_juego', 'a': 'propio', 'filtro': 'aliado'},"zonas":["tope_castillo"],"a":lado}}
            if (pasos and pasos[0]==primero and len(pasos) in (1,2)
                    and all(o.get("ref")==ref for o in capturas)
                    and (len(pasos)==1 and not capturas or len(pasos)==2 and pasos[1].get("v")=="barajar"
                         and isinstance((pasos[1].get("params") or {}).get("carta"),dict)
                         and pasos[1]["params"]["carta"].get("ref")==ref)):
                extra.update(modo=modo,
                    castillo_asiento=marco.controlador if lado=="propio" else 1-marco.controlador,
                    cementerio_asiento=marco.controlador if lado_cem=="propio" else 1-marco.controlador)
    if (marco.tipo=="activada" and marco.clave=="activada:aho_destierra_y_castillo"
            and impresion(g,c)==("libertadores","2225") and c.zona.en_juego
            and c.jugador_de_juego==marco.controlador and c.identidad_copia==marco.identidad
            and marco is g._marco_ambito_actual() and g._marco_por_id(marco.id) is marco
            and not marco.en_e and not marco.ejecutada and not marco.cancelada
            and cabecera=="activada"):
        p=g.elecciones[0] if g.elecciones else None
        modo=eventos[inicio].get("opcion")
        if (p is not None and p.tipo.value=="respuesta" and p.marco==marco.id
                and p.jugador==g.quien_decide() and modo in {"castillo_propio","castillo_rival"}
                and len(capturas)==1 and capturas[0].get("ref")=="obj"):
            lado=modo.split("_")[-1]
            pasos=g._pasos_previstos(marco)
            if (len(pasos)==2 and pasos[0].get("v")=="desterrar"
                    and pasos[1]=={"v":"desterrar_tope","params":{"n":5,"a":lado}}):
                extra.update(modo=modo,castillo_asiento=marco.controlador if lado=="propio" else 1-marco.controlador)
    # C20: the exact paid Bastón already has actor-owned cost choices and
    # public declared targets. Publish just the chosen public mode in D,
    # using the same labels as activacion_con_coste_auditada.
    from myl.engine.cards import CardType
    # C158: exact public chosen mode of the live Castillo on the board.
    # The paid activation header is already public; do not add card refs
    # from either Castle or promote an old/loan/cancelled frame.
    if (marco.tipo=="activada" and marco.clave=="activada:castillo_dracula_pagar_oro_tres_modos"
            and impresion(g,c)==("dracula","1033") and c.zona is Z.LINEA_APOYO
            and c.jugador_de_juego==marco.controlador
            and g.state.tipo_efectivo(c) is CardType.TOTEM
            and c.identidad_copia==marco.identidad and not capturas
            and marco is g._marco_ambito_actual() and g._marco_por_id(marco.id) is marco
            and not marco.en_e and not marco.ejecutada and not marco.cancelada
            and cabecera=="activada"):
        p=g.elecciones[0] if g.elecciones else None
        if p is not None and p.tipo.value=="respuesta" and p.marco==marco.id and p.jugador==g.quien_decide():
            modo=eventos[inicio].get("opcion")
            programa=g._pasos_previstos(marco)
            if modo=="bota_cinco" and programa==[{"v":"botar","params":{"n":5,"a":"rival"}}]:
                extra["modo"]="castillo_bota_cinco"
                extra["castillo_asiento"]=1-marco.controlador
            elif modo=="sin_dano_combate" and programa==[{"v":"suprimir_dano","params":{"via":"combate","alcance":"controlador","vigencia":"inicio_turno_propio"}}]:
                extra["modo"]="castillo_sin_dano_combate"
                extra["jugador_asiento"]=marco.controlador
            elif modo=="inmune_oponentes" and programa==[{"v":"proteger_jugador","params":{"duracion":"proximo_turno"}}]:
                extra["modo"]="castillo_inmune_oponentes"
                extra["jugador_asiento"]=marco.controlador
    if (marco.tipo=="activada" and marco.clave=="activada:baston_guerra_cancela_o_fuerza"
            and impresion(g,c)==("dracula","1221") and c.zona is Z.ORO_PAGADO
            and c.jugador_de_juego==marco.controlador
            and c.identidad_copia==marco.identidad
            and marco is g._marco_ambito_actual() and g._marco_por_id(marco.id) is marco
            and not marco.en_e and not marco.ejecutada and not marco.cancelada
            and cabecera=="activada"):
        p=g.elecciones[0] if g.elecciones else None
        if p is not None and p.tipo.value=="respuesta" and p.marco==marco.id:
            # Public activation header comes from Game (opcion exacta).
            baston_modo_c20=eventos[inicio].get("opcion")
            ranura=("aliado" if baston_modo_c20=="cancelar_ataque" else "aliados")
            cantidad_valida=(len(capturas)==1 if baston_modo_c20=="cancelar_ataque"
                              else 0<=len(capturas)<=3)
            # Empty 'hasta' is legitimate and has no declaration event.
            anunciadas=[{"ref":o.get("ref"),"uid":o.get("uid"),"zona":o.get("zona")}
                        for o in capturas]
            if (baston_modo_c20 in ("cancelar_ataque","fuerza")
                    and cantidad_valida and all(o.get("ref")==ranura for o in capturas)
                    and (not capturas or decl.get("objetivos")==anunciadas)):
                extra["modo"]=("baston_cancelar_ataque" if baston_modo_c20=="cancelar_ataque"
                               else "baston_aumentar_fuerza")
    if (marco.tipo=="disparada" and marco.clave=="etb:hawkins_roba_o_busca"
            and impresion(g,c)==("dracula","1090") and c.identidad_copia==marco.identidad
            and c.jugador_de_juego==marco.controlador and not capturas
            and marco is g._marco_ambito_actual() and g._marco_por_id(marco.id) is marco
            and not marco.en_e and not marco.ejecutada and not marco.cancelada):
        p=g.elecciones[0] if g.elecciones else None
        if p is not None and p.tipo.value=="respuesta" and p.marco==marco.id:
            pasos=g._pasos_previstos(marco)
            if pasos==[{"v":"robar","params":{"n":2}},{"v":"descartar","params":{"n":1}}]:
                extra["modo"]="robar"
            elif pasos==[{"v":"buscar","params":{"n":1,"origen":"castillo_propio",
                                                "destino":"mano","filtro":"arma"}}]:
                extra["modo"]="buscar"
    if (marco.tipo=="disparada" and marco.clave in {"etb:patrulla_busca_arma","ataque:patrulla_busca_arma"}
            and impresion(g,c)==("dracula","1110") and c.identidad_copia==marco.identidad
            and c.jugador_de_juego==marco.controlador
            and marco is g._marco_ambito_actual() and not marco.en_e
            and not marco.ejecutada and not marco.cancelada):
        p=g.elecciones[0] if g.elecciones else None
        if p is not None and p.tipo.value=="respuesta" and p.marco==marco.id:
            pasos=g._pasos_previstos(marco)
            if len(pasos)==1 and pasos[0].get("v")=="buscar":
                prm=pasos[0].get("params") or {};zona=prm.get("origen")
                if ((zona=="castillo_propio" and not capturas and not prm.get("carta"))
                        or (zona=="cementerio_propio" and len(capturas)==1
                            and capturas[0].get("ref")=="patrulla_cem"
                            and isinstance(prm.get("carta"),dict)
                            and prm["carta"].get("ref")=="patrulla_cem")):
                    extra["modo"]=zona
    if daga:
        pasos=g._pasos_previstos(marco)
        if any(x.get("v")=="poner_en_oro_pagado" for x in pasos):
            extra["modo"]="oro"
        elif any(x.get("v")=="buscar" for x in pasos):
            extra["modo"]="buscar"
    if rafael:
        cuerpos=[p for p in marco.programa_efecto if isinstance(p,dict)
                 and p.get("clave")==marco.clave and p.get("evento")=="etb"]
        if len(cuerpos)==1:
            rutas=[x.get("params") or {} for x in cuerpos[0].get("pasos",())
                   if isinstance(x,dict) and x.get("op")=="declarar_objetivos_habilidad"]
            if len(rutas)==1 and rutas[0].get("fuente_uid")==c.uid:
                modo=g._modos_decl.get(rutas[0].get("d_decl"))
                if modo in ("barajar","robar"):
                    extra["modo"]=modo
    if templo:
        cuerpos=[p for p in marco.programa_efecto if isinstance(p,dict)
                 and p.get("clave")==marco.clave and p.get("evento")=="etb"]
        if len(cuerpos)==1:
            rutas=[x.get("params") or {} for x in cuerpos[0].get("pasos",())
                   if isinstance(x,dict) and x.get("op")=="declarar_objetivos_habilidad"]
            if len(rutas)==1 and rutas[0].get("fuente_uid")==c.uid:
                modo=g._modos_decl.get(rutas[0].get("d_decl"))
                if modo in ("barajar_en_juego","buscar"):
                    extra["modo"]=modo
    if (marco.tipo=="activada" and marco.clave=="activada:ereshkigal_reparte_dos_cementerios"
            and impresion(g,c)==("titanes","4273") and capturas):
        extra["modo"]="repartir_cementerios"
        extra["reparto_publico"]={verbo:objetivos_publicos_capturados(
            g,v,[o for o in capturas if str(o.get("ref","")).startswith(f"eresh_{verbo}_")],decl)
            for verbo in ("barajar","desterrar")}
    if (marco.tipo=="activada" and marco.clave=="activada:estaca_martillo_baraja_o_busca"
            and impresion(g,c)==("dracula","1032") and c.zona is Z.LINEA_APOYO
            and c.jugador_de_juego==marco.controlador and c.identidad_copia==marco.identidad
            and marco is g._marco_ambito_actual() and g._marco_por_id(marco.id) is marco
            and not marco.en_e and not marco.ejecutada and not marco.cancelada
            and cabecera=="activada" and eventos[inicio].get("opcion")=="barajar"
            and len(capturas)==1 and capturas[0].get("ref")=="aliado"):
        p=g.elecciones[0] if g.elecciones else None
        cap=capturas[0]
        if (p is not None and p.tipo.value=="respuesta" and p.marco==marco.id
                and decl.get("objetivos")==[{"ref":"aliado","uid":cap.get("uid"),"zona":cap.get("zona")}]):
            extra["modo"]="estaca_martillo_barajar"
    if marco.clave=="activada:dracula_cancela_ataques" and (
            ed.get("slug")=="titanes" and str(d.numero).lstrip("0") in {"4056","4297"}):
        extra["modo"]="cancelar_hasta_dos_ataques"
    if ed.get("slug") in ("ayd_vigilantes","onyria") and str(d.numero).lstrip("0") in ("234","3333"):
        r={
            "etb:alicia_wonderland_dos_costes":"mostrar_dos_aliados_de_distinto_coste",
            "etb:mostrar_aliados_costes_distintos":"mostrar_dos_aliados_de_distinto_coste",
            "etb:alicia_wonderland_nombra_silencio":"nombrar_para_silenciar",
            "etb:alicia_nombra_silencio":"nombrar_para_silenciar",
        }.get(marco.clave)
        if r:extra["efecto_publico"]=r
    return {"tipo":"habilidad_publica","asiento":marco.controlador,"fuente":v.por_uid[c.uid],**extra,
            "nombre":d.nombre,"edicion":ed.get("slug"),"numero":d.numero,
            "motivo_publico":cabecera,"texto_impreso":texto_impreso_efectivo(g,d)[:680],
            "objetivos_publicos":publico}

def liberona_mostradas(g,j,v,acciones):
    """Solo las 4 cartas reveladas publicamente durante este efecto exacto."""
    p=g.elecciones[0] if g.elecciones else None
    if (p is None or p.jugador!=j or p.jugador_programa!=j or not p.privada
            or p.candidatos_etiquetas or p.orden_etiquetas):
        return None
    if (p.parametro not in ("mano_obligatoria","mano_opcional","orden_liberona")
            or p.clave!=f"liberona:{j}:{'ordenar_tope' if p.parametro=='orden_liberona' else p.parametro}"):
        return None
    if (p.tipo.value!="orden" if p.parametro=="orden_liberona" else p.tipo.value!="cartas"):
        return None
    ev=next((e for e in reversed(g.eventos_publicos())
        if e.get("tipo")=="mostrar_resuelto" and e.get("motivo")=="liberona_mostrar"
        and e.get("jugador")==j and e.get("castillo")==j and e.get("turno")==g.state.turno),None)
    if ev is None:return None
    publicas=ev.get("reveladas",())
    can=set(p.candidatos);marca=tuple(p.eleccion_uids)
    if (len(can)!=len(p.candidatos) or not 1<=len(can)<=len(publicas)<=4
            or not can<=set(publicas) or not set(marca)<=can):
        return None
    datos={}
    for u in can:
        c=g._buscar_instancia(u)
        if (c is None or c.zona is not Z.CASTILLO or c.owner!=j or c.def_id<0
                or not any(x is c for x in g.state.jugadores[j].castillo)):
            return None
        d=g.db.get(c.def_id); e=g.db.ediciones.get(d.edicion_id) or {}
        datos[u]={"edicion":e.get("slug"),"numero":d.numero,"nombre":d.nombre,
                  "tipo":d.tipo.value,"coste_impreso":d.coste_oro,
                  "texto_impreso":(texto_impreso_efectivo(g,d) or "")[:680]}
    orden=sorted(datos,key=lambda u:(datos[u]["nombre"].casefold(),str(datos[u]["edicion"]),
                                     str(datos[u]["numero"]),u))
    refs={u:f"m{i+1}" for i,u in enumerate(orden)}
    menu=[]
    for a in acciones:
        if p.tipo.value=="orden":
            if a.tipo is not A.ELEGIR_ORDEN or a.uid not in can or a.uid in marca:return None
            menu.append((a,{"tipo":"ordenar_carta_mostrada","agregar":refs[a.uid]}))
        else:
            if a.tipo is not A.ELEGIR_CARTAS or len(a.uids)>1 or not set(a.uids)<=can:return None
            if a.uids:menu.append((a,{"tipo":"elegir_carta_mostrada","agregar":refs[a.uids[0]]}))
            elif p.minimo==0:menu.append((a,{"tipo":"declinar_carta_adicional"}))
            else:return None
    if not menu:return None
    menu.sort(key=lambda t:t[1].get("agregar",""))
    ctx={"tipo":"liberona_cartas_ya_mostradas",
         "etapa":p.parametro,"candidatas":[{"ref":refs[u],**datos[u]} for u in orden],
         "seleccionadas":[refs[u] for u in marca],"minimo":p.minimo,"maximo":p.maximo,
         "destino_indicado":"Tope del Castillo" if p.tipo.value=="orden" else "Mano"}
    return ctx,menu,refs
