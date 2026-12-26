"""Planes de coste relativos a impresiones auditadas de Drácula."""
from itertools import combinations
from .cards import Zone


def valva(g,c):
    if c is None or c.def_id<0:
        return False
    d=g.db.get(c.def_id)
    return g.db.ediciones[d.edicion_id].get("slug")=="dracula" and str(d.numero)=="1059"


def valva_pagable(g,j,c,seleccion,minimo,por,reentrada=None):
    """Consulta monto B tras simular solo salidas de coste; sin disparos ni RNG real."""
    reentrada=reentrada or {}
    v=g
    if seleccion:
        from .titanes_costes import _proyeccion

        v=_proyeccion(g)
        v.elecciones=[]
        for carta in seleccion:
            copia=v._buscar_instancia(carta.uid)
            if copia is None or not copia.zona.en_juego:
                return False
            v.state.mover(copia,Zone.CEMENTERIO,razon="preparar_pago_valva")
        c=v._buscar_instancia(c.uid)
    d=v.db.get(c.def_id)
    reduccion=reentrada.get("reduccion_coste")
    u, suelo=reduccion or (0,None)
    if seleccion:
        u+=len(seleccion)*por
        suelo=minimo if suelo is None else min(suelo,minimo)
    recorte=(u,suelo) if u else None
    coste=v.coste_efectivo(c,jugador=j,reduccion_efecto=recorte)
    coste=max(0,coste-reentrada.get("oros_menos",0))
    return v.estado_pago_oro(
        j,coste,v._filtro_oro_para_jugar(d),coste_impreso=d.coste_oro,
        razas_carta=v._razas_oro_para_jugar(d),carta_jugada=c)[0]


def valva_existe_paquete(g,j,c,pool,n,minimo,por,reentrada=None,prefijo=()):
    elegibles={x.uid:x for x in pool}
    if (len(prefijo)>n or len(set(prefijo))!=len(prefijo)
           or any(uid not in elegibles for uid in prefijo)):
        return False
    marcadas=tuple(elegibles[uid] for uid in prefijo)
    restantes=[x for x in pool if x.uid not in prefijo]
    return any(valva_pagable(g,j,c,marcadas+grupo,minimo,por,reentrada)
               for grupo in combinations(restantes,n-len(prefijo)))
