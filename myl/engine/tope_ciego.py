"""Protótipo aislado: el intento de Liberar Esclavos no enumera el tope oculto."""
from __future__ import annotations
from .actions import Action,ActionType as A
from .cards import Zone
from .elecciones import EleccionPendiente,TipoEleccion
from .timing import TP

def habilitado(g,j,*,paso_b=False,solo_talismanes=False,ventana=None):
    st=g.state
    return (not st.terminada and not g.elecciones and ventana is None
        and st.ventana_fase is None and bool(st.jugadores[j].castillo)
        and st.tp in (TP.VIGILIA_LIBRE,TP.GUERRA_TALISMANES,TP.FASE_FINAL_LIBRE)
        and j in st.liberar_esclavos_hasta_fin_propio
        and g.prohibicion_jugar_desde_zona(j,Zone.CASTILLO) is None)

def autorizada(g,c,j):
    llave=getattr(g,"_liberar_tope_ciego_autorizado",None)
    return (llave is not None and c is not None
          and llave==(j,c.uid,c.identidad_copia,g.state.turno))

def _opciones(g,j,c):
    st=g.state
    # La enumeración concreta solo ocurre después del intento, dentro del
    # árbitro. Nunca se copia o hace visible la lista cruda de candidatos.
    anterior=getattr(g,"_consulta_tope_ciego",None)
    g._consulta_tope_ciego=(j,c.uid,c.identidad_copia,st.turno)
    try:
        return tuple(a for a in g._acciones_jugar(st.jugadores[j],
            solo_talismanes=st.tp is TP.GUERRA_TALISMANES,
            paso_b=st.tp is TP.FASE_FINAL_LIBRE,_tope_intentado=c)
            if a.tipo is A.JUGAR_CARTA and a.via_castillo and a.uid==c.uid)
    finally:
        if anterior is None:
            del g._consulta_tope_ciego
        else:
            g._consulta_tope_ciego=anterior

def iniciar(g,j,a):
    from .game import GameError
    if a!=Action(A.INTENTAR_JUGAR_TOPE) or g.quien_decide()!=j or not habilitado(g,j):
        raise GameError("el intento ciego no está disponible")
    st=g.state
    c=st.jugadores[j].castillo[0]
    identidad=c.identidad_copia
    uid=c.uid
    fase=st.tp
    turno=st.turno
    opciones=_opciones(g,j,c)
    if not opciones:
        st.log.add_privado("intento_tope_libera_sin_jugada",j,destinatarios=(j,))
        return
    def resolver(gg,preferida):
        st2=gg.state
        castillo=st2.jugadores[j].castillo
        actual=castillo[0] if castillo else None
        if (st2.tp is not fase or st2.turno!=turno or gg.quien_decide()!=j
                or not habilitado(gg,j) or actual is None or actual.uid!=uid
                or actual.identidad_copia!=identidad or actual.zona is not Zone.CASTILLO
                or preferida not in _opciones(gg,j,actual)):
            st2.log.add_privado("intento_tope_libera_no_vigente",j,destinatarios=(j,))
            return
        gg._liberar_tope_ciego_autorizado=(j,uid,identidad,turno)
        gg._ejecutando_tope_ciego=True
        try:
            return gg._aplicar_impl(preferida)
        finally:
            gg._ejecutando_tope_ciego=False
            if not gg.elecciones:
                gg._liberar_tope_ciego_autorizado=None
    if len(opciones)==1:
        return resolver(g,opciones[0])
    m={f"jugar_{i+1}":opt for i,opt in enumerate(opciones)}
    p=EleccionPendiente(clave=f"liberar_tope_ciego_decidir:{j}",jugador=j,
         tipo=TipoEleccion.OPCION,opciones=tuple(m),parametro="liberar_tope_ciego",
         prompt="Elige cómo jugar la carta de tu tope",privada=True,jugador_programa=j)
    p.contexto_paso_pendiente={"tope_ciego_uid":uid,"tope_ciego_identidad":identidad,
                               "alternativas_tope_ciego":m}
    p.al_resolver=lambda gg: resolver(gg,m[p.eleccion_uids[0]])
    g.elecciones.append(p)
