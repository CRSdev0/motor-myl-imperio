"""Paquetes de reduccion propios de Angel del Desierto LTD-089-157 C."""
from .cards import Zone,puede_interactuar

def angel(g,c):
    if c is None or c.def_id<0:
        return False
    d=g.db.get(c.def_id)
    return (g.db.ediciones.get(d.edicion_id,{}).get("slug")=="libertadores"
            and str(d.numero)=="2098" and c.zona is Zone.MANO)

def elegibles(g,j,c):
    if not angel(g,c) or c.owner!=j or g.prohibe_reducir_costes(j)[0]:
        return []
    out=[]
    for p in g.state.jugadores:
        for z in (Zone.LINEA_DEFENSA,Zone.LINEA_ATAQUE,Zone.LINEA_APOYO,
                  Zone.RESERVA_ORO,Zone.ORO_PAGADO):
            for x in p.zona(z):
                if (x.uid!=c.uid and x.zona is z and x.jugador_de_juego==j
                        and puede_interactuar(x) and g.puede_destruir(x,fuente=c)):
                    out.append(x)
    return list({x.uid:x for x in out}.values())

def pagable(g,j,c,sacrificio=None,reentrada=None):
    if not angel(g,c) or c.owner!=j or not g.puede_jugar_carta(j,c)[0]:
        return False
    reentrada=reentrada or {}
    v=g
    if sacrificio is not None:
        if sacrificio not in elegibles(g,j,c):
            return False
        from .titanes_costes import _proyeccion
        v=_proyeccion(g)
        v.elecciones=[]
        x=v._buscar_instancia(sacrificio.uid)
        if x is None or v.state._tenedor_de(x) is None or not x.zona.en_juego:
            return False
        v.state.mover(x,Zone.CEMENTERIO,razon="preparar_pago_angel")
        if x.zona is not Zone.CEMENTERIO:
            return False
        c=v._buscar_instancia(c.uid)
        if not angel(v,c) or not v.puede_jugar_carta(j,c)[0]:
            return False
        if v.prohibe_reducir_costes(j)[0]:
            return False
    d=v.db.get(c.def_id)
    u,suelo=reentrada.get("reduccion_coste") or (0,None)
    if sacrificio is not None:
        u+=2
        suelo=0 if suelo is None else min(suelo,0)
    importe=v.coste_efectivo(c,jugador=j,reduccion_efecto=(u,suelo) if u else None)
    b1=max(0,importe-v.coste_adicional_total(c,j))
    importe=max(0,importe-reentrada.get("oros_menos",0))
    return v.estado_pago_oro(j,importe,v._filtro_oro_para_jugar(d),
        coste_impreso=d.coste_oro,coste_b1=b1,razas_carta=v._razas_oro_para_jugar(d),
        carta_jugada=c,seleccion_oro_virtual=reentrada.get("seleccion_oro_virtual"))[0]

def candidatos(g,j,c,reentrada=None):
    return [x for x in elegibles(g,j,c) if pagable(g,j,c,x,reentrada)]

def opciones(g,j,c,reentrada=None):
    out=[]
    if pagable(g,j,c,None,reentrada):
        out.append("0")
    if any(pagable(g,j,c,x,reentrada) for x in elegibles(g,j,c)):
        out.append("1")
    return tuple(out)
