"""Paso A/B de Remate y Alfa: solo las impresiones expresamente auditadas."""
from copy import copy, deepcopy
from itertools import combinations
from weakref import ref
from .cards import Zone

def impresion(g, carta, numeros):
    if carta is None or carta.def_id < 0:
        return False
    d = g.db.get(carta.def_id)
    return (g.db.ediciones.get(d.edicion_id, {}).get("slug") == "titanes"
            and str(d.numero) in numeros)

def _proyeccion(g):
    # Sin reentrar al protocolo, sin aplicar una acción ni resolver elecciones.
    # Comparte definiciones inmutables, no estado, créditos, log ni RNG.
    from .log import EventLog
    log = EventLog(partida_id=g.log.partida_id)
    log._events = list(g.log.events)
    log.tick = g.log.tick
    # Los diccionarios del catálogo y el registro de programas son
    # configuración de solo lectura para estas consultas. Solo clonamos el
    # estado de partida y los marcos de pago, no el grafo entero de Game.
    vista = copy(g)
    memo = {id(g):vista,id(g.db):g.db,id(g.log):log}
    vista.rng = deepcopy(g.rng,memo)
    vista.log = log
    vista.state = deepcopy(g.state,memo)
    vista.state._juego = ref(vista)
    for nombre in tuple(vista.state.__dict__):
        if nombre.startswith("_callback_"):
            setattr(vista.state,nombre,None)
    for nombre in tuple(vista.__dict__):
        if nombre.startswith("_cache"):
            vista.__dict__.pop(nombre)
    vista.en_curso = deepcopy(g.en_curso,memo)
    vista._validando_jugables = set(getattr(g,"_validando_jugables",()))
    # La proyeccion no comparte la cola de elecciones ni dispara «cuando sea
    # pagado»: una consulta nunca puede abrir una ventana en la partida real.
    vista.elecciones = list(g.elecciones)
    vista.disparar_observadores_oro_pagado = lambda *args: {"disparadores": []}
    vista.disparar_oro_pagado = lambda *args, **kw: {"disparadores": []}
    return vista

def _datos_oro(g, c, j, *, reduccion=None):
    d = g.db.get(c.def_id)
    imp = d.coste_oro
    coste = g.coste_efectivo(c, jugador=j, reduccion_efecto=reduccion)
    b1 = max(0, coste - g.coste_adicional_total(c, j))
    return coste,b1,imp,g._filtro_oro_para_jugar(d),g._razas_oro_para_jugar(d)

def remate_habilitado(g, fuente, ranura):
    return (ranura.get("clave") == "remate_jugar"
            and impresion(g, fuente, {"4294"})
            and not fuente.jugandose)

def remate_tras_pago(g, fuente, j, objetivo, reduccion, *, virtual=None,
                     fisico=None, prefijo=None):
    """¿Hay un pago exacto de Remate que conserve recursos para jugar el blanco?

    El pago que se simula es solo el del Talismán, no su resolución ni Paso D.
    Una modificación posterior no permite cambiar el blanco declarado.
    """
    from .continuas import unidades_oro
    from .costes import _oros_fisicos_elegibles
    from .game import GameError
    from .oro_virtual import iterar_asignaciones_oro_virtual

    importe,b1,imp,filtro,razas = _datos_oro(g, fuente, j)
    p = g.state.jugadores[j]
    clave = g._clave_oro_jugada(fuente)
    plan = p.planificar_consumo_oro_virtual(
        importe, filtro, coste_impreso=imp, razas_carta=razas,
        seleccion=virtual, carta_jugada=clave)
    if plan.requiere_eleccion and virtual is None:
        propuestas = iterar_asignaciones_oro_virtual(
            p.creditos_oro_virtual, importe, tipo_carta=filtro,
            coste_impreso=imp, razas_carta=razas, carta_jugada=clave)
    elif plan.motivo:
        return False
    else:
        propuestas = (plan.asignaciones,)
    recursos = _oros_fisicos_elegibles(g, j)
    unidades = {o.uid: unidades_oro(
        g,o,filtro_oro=filtro,coste_impreso=b1) for o in recursos}
    for asignacion in propuestas:
        faltan = importe - sum(n for _,n in asignacion)
        elegibles = [o for o in recursos if unidades[o.uid]>0]
        if fisico is not None:
            paquetes = (tuple(fisico),)
        elif (getattr(g, "_pago_fisico_interactivo", False)
              and 0 < faltan < len(elegibles)
              and all(unidades[o.uid]==1 for o in elegibles)):
            dadas = set(prefijo or ())
            if len(dadas)>faltan or not dadas <= set(unidades):
                continue
            inic = tuple((o.uid,o.identidad_copia) for o in elegibles if o.uid in dadas)
            restantes = ((o.uid,o.identidad_copia) for o in elegibles if o.uid not in dadas)
            paquetes = (inic+extra for extra in combinations(restantes,faltan-len(inic)))
        else:
            paquetes = (None,)
        for paquete in paquetes:
            ensayo = _proyeccion(g)
            origen = ensayo._buscar_instancia(fuente.uid)
            candidato = ensayo._buscar_instancia(objetivo.uid)
            try:
                pagado = ensayo._pagar_coste(
                    j, importe, origen.uid, motivo="proyeccion de pago",
                    filtro_oro=filtro, coste_impreso=imp, coste_b1=b1,
                    razas_carta=razas, seleccion_oro_virtual=asignacion,
                    carta_jugada=origen,
                    _oro_fisico_uids=tuple(u for u,_ in paquete) if paquete is not None else None,
                    _oro_fisico_copias=tuple(t for _,t in paquete) if paquete is not None else None)
            except GameError:
                continue
            if pagado and ensayo.puede_jugar_por_efecto(
                    j, candidato, reduccion_coste=reduccion)[0]:
                return True
    return False

def _alfa_coste_pagable(g, carta, jugador, *, base=None, seleccion=None):
    importe,b1,imp,filtro,razas = _datos_oro(g,carta,jugador,reduccion=base)
    return g.estado_pago_oro(jugador,importe,filtro,coste_impreso=imp,
            coste_b1=b1,razas_carta=razas,seleccion_oro_virtual=seleccion,
            carta_jugada=carta)[0]

def alfa_candidatas(g, carta, jugador, *, anterior=None, seleccion=None):
    """Una sola carta: descartar de Mano O destruir una que controlas.

    Simula su salida antes de evaluar Oro físico/virtual y continuas;
    un Oro de Reserva sacrificado no puede ser contado también como pago.
    """
    if (carta.zona is not Zone.MANO or g._exige_coste_impreso(carta)
            or g.prohibe_reducir_costes(jugador)[0]):
        return []
    p = g.state.jugadores[jugador]
    anterior = g._normalizar_reduccion_coste(anterior)
    base = (2 + (anterior[0] if anterior else 0),
            min(1,anterior[1]) if anterior and anterior[1] is not None else 1)
    c0,_,_,_,_ = _datos_oro(g,carta,jugador,reduccion=anterior)
    c1,_,_,_,_ = _datos_oro(g,carta,jugador,reduccion=base)
    if c1 >= c0:
        return []
    lim = g._limite_mano_2076(jugador)
    mano = () if lim is not None and lim <= p.cartas_mano_2076_este_turno else p.mano
    candidatas = [k for k in mano if k is not carta and k.def_id >= 0 and k.puede_interactuar()]
    candidatas.extend(k for z in Zone if z.en_juego for k in p.zona(z)
                      if k is not carta and k.def_id >= 0 and k.controller == jugador and k.puede_interactuar()
                      and g.puede_destruir(k,fuente=carta))
    viables = []
    for k in candidatas:
        sombra = _proyeccion(g)
        alias = sombra._buscar_instancia(carta.uid)
        sacrificio = sombra._buscar_instancia(k.uid)
        # Conserva el destino, auras, anexos y saldo del árbitro sin resolver
        # disparadas anticipadamente; esas se capturan en el C de la jugada.
        sombra.state.mover(sacrificio, Zone.CEMENTERIO, razon="proyeccion_coste_alfa")
        if (sombra.puede_jugar_carta(jugador,alias)[0]
                and sombra.puede_entrar_en_juego(alias,jugador,via="jugar")[0]
                and _alfa_coste_pagable(sombra,alias,jugador,base=base,seleccion=seleccion)):
            viables.append(k)
    return viables

def ofrecer_alfa(g, carta, jugador, reentrada):
    from .elecciones import EleccionPendiente, TipoEleccion
    from .game import GameError
    anterior = reentrada.get("reduccion_coste")
    seleccion = reentrada.get("seleccion_oro_virtual")
    elegibles = alfa_candidatas(g,carta,jugador,anterior=anterior,seleccion=seleccion)
    normal = _alfa_coste_pagable(g,carta,jugador,base=anterior,seleccion=seleccion)
    if not elegibles:
        if not normal:
            raise GameError("no hay un paquete completo de sacrificio y Oro para Alfa Hembra")
        return None
    fuente = (carta.uid,carta.identidad_copia,carta.zona)
    capturas = {x.uid:(x.identidad_copia,x.zona) for x in elegibles}
    p = EleccionPendiente(
        clave=f"jugar_alfa_reduccion:{carta.uid}", jugador=jugador,
        tipo=TipoEleccion.CARTAS, candidatos=list(capturas),
        minimo=0 if normal else 1, maximo=1, n=1,
        parametro="seleccion", jugador_programa=jugador,
        prompt="Descarta de tu Mano o destruye una carta que controlas para reducir el coste en 2 Oros.")
    def valida(uids):
        f = g._buscar_instancia(fuente[0])
        if (f is not carta or (f.uid,f.identidad_copia,f.zona)!=fuente):
            return False
        if not uids:
            return bool(normal and _alfa_coste_pagable(g,f,jugador,base=anterior,seleccion=seleccion))
        if len(uids)!=1:
            return False
        k=g._buscar_instancia(uids[0])
        return bool(k is not None and capturas.get(k.uid)==(k.identidad_copia,k.zona)
                    and any(y is k for y in alfa_candidatas(
                        g,f,jugador,anterior=anterior,seleccion=seleccion)))
    p.validador_eleccion=p.validador_cierre=valida
    def reanuda(gg):
        eleccion=tuple(p.eleccion_uids)
        if not valida(eleccion):
            raise GameError("la copia del sacrificio o su presupuesto ya no son válidos")
        kwargs={**reentrada,"descarte_decidido":True,"destruir_decidido":True}
        if eleccion:
            k=gg._buscar_instancia(eleccion[0])
            descarta=k.zona is Zone.MANO
            with gg._pago_con_paso_c() as cola:
                if descarta:
                    pagadas=gg.descartar_varias(jugador,[k],origen="coste",fuente=carta)
                else:
                    pagadas=gg.destruir_varias([k],razon="coste_destruir",fuente=carta,
                                                exigir_todas=True,_prevalidado=True)
            if pagadas != [k.uid]:
                raise GameError("no se pudo pagar el sacrificio de Alfa")
            kwargs["descuento_descarte" if descarta else "descuento_destruir"]=2
            kwargs["_pasos_coste_alfa"]=tuple(cola)
        return gg._jugar_carta(jugador,carta.uid,kwargs.pop("objetivo",None),**kwargs)
    p.al_resolver=reanuda
    g.elecciones.append(p)
    return {"estado":"pendiente_de_destruir","movida":False,"completado":False,"pendientes":[p]}

def contextos_coste_alfa(g,pasos):
    """Convierte únicamente los nacimientos del sacrificio en tareas de C."""
    salida=[]
    for x in pasos:
        op,p=x["op"],x["params"]
        if op=="nacidas_despachar_diferidas":
            salida.extend(contextos_coste_alfa(g,p["partes"]))
        elif op=="salidas_despachar_diferidas":
            salida.append(("salida",g._preparar_salidas_lote(p["items"])))
        elif op=="descarte_despachar_diferido":
            salida.append(("descarte",p["contexto"]))
        else:
            raise AssertionError(f"paso de coste de Alfa inesperado: {op}")
    return salida
