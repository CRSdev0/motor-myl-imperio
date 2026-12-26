"""Contract of Escudo Estelar #4053 public API. Fixtures, not modified card data."""
import unittest
from myl.engine.marcos import MarcoEvento
from myl.engine import Action, ActionType as A, GameError, Zone as Z, TP
from tests.test_cartera_compuestas import escena
from tests.plantilla_titanes import colocar_titanes as TT
from tests.plantilla_cartas import colocar as V
from tests.plantilla_dracula import colocar_dracula as D
from tests.plantilla_onyria import colocar_onyria as N

def meter(poner,g,j,n,z):
    c=poner(g,j,n,z)
    if z.en_juego:
        c.turno_entrada_juego=g.state.turno-1
        g.registrar_habilidades_de(c)
    return c

def acciones(g,c,clase=A.JUGAR_CARTA):
    return [a for a in g.acciones_legales() if a.uid==c.uid and a.tipo is clase]

def actuar(g,a):
    assert a in g.acciones_legales(),(str(a),g.quien_decide(),g.state.tp.name)
    g.aplicar(a)

def llevar(g,hasta=lambda:False,n=85):
    for _ in range(n):
        if hasta():
            return True
        if not g.elecciones:
            return False
        p=g.elecciones[0]
        ac=g.acciones_legales()
        if p.tipo.value=="respuesta": actuar(g,Action.no_responder());continue
        assert ac, (p.tipo.value,p.clave)
        actuar(g,min(ac,key=lambda a:len(a.uids)))
    raise AssertionError("no finaliza la secuencia de elecciones")

def subir(g,j,*cartas):
    cast=g.state.jugadores[j].castillo
    for c in reversed(cartas):
        cast.remove(c)
        cast.appendleft(c)

def fase(g,hasta,n=120):
    for _ in range(n):
        if hasta():return
        if g.elecciones:
            llevar(g,hasta);continue
        g.auto_avanzar()
        if hasta() or g.elecciones:continue
        ac=g.acciones_legales()
        candidatos=[a for a in ac if a.tipo.name in (
            "CERRAR_VENTANA_ORO","CERRAR_VENTANA_FASE","CERRAR_VIGILIA","OMITIR_BATALLA","SALTAR_BATALLA",
            "CERRAR_FASE_FINAL","PASAR_PRIORIDAD","NO_RESPONDER","DECLARAR_BLOQUEO",
            "DECLARAR_ATAQUE","DESCARTAR")]
        assert candidatos,(g.state.tp.name,[str(x) for x in ac])
        actuar(g,min(candidatos,key=lambda a:len(a.uids)+len(a.pares)))
    raise AssertionError("fase no alcanzada")

def probar(modo,j=0,propio=False,medio=True,aceptado=None):
    g=escena(j)
    g.modo_ventana_respuesta="siempre"
    k=j if propio else 1-j
    imp,poner,tipo,z,coste={
        "c0":(4128,TT,A.JUGAR_CARTA,Z.MANO,0),
        "c1":(4050,TT,A.JUGAR_CARTA,Z.MANO,1),
        "c2":(3028,N,A.JUGAR_CARTA,Z.MANO,2),
        "c2-a-b1":(4264,TT,A.JUGAR_CARTA,Z.MANO,2),
        "hab1":(4030,TT,A.ACTIVAR_HABILIDAD,Z.CEMENTERIO,1),
        "habOro":(1212,D,A.ACTIVAR_HABILIDAD,Z.RESERVA_ORO,None),
    }[modo]
    fuente=meter(poner,g,j,imp,z)
    assert g.db.get(fuente.def_id).coste_oro==coste
    esc=meter(TT,g,k,4053,Z.MANO)
    pago=meter(V,g,k,227,Z.RESERVA_ORO) if medio else None
    for _ in range(1 if modo=="c2-a-b1" else coste or 0): meter(V,g,j,227,Z.RESERVA_ORO)
    oro=tot=lamec=None
    if modo=="c1":
        oro=meter(V,g,j,25,Z.CASTILLO);tot=meter(D,g,j,1226,Z.CASTILLO)
        subir(g,j,oro,tot)
        ve=meter(N,g,j,3266,Z.LINEA_DEFENSA)
        actuar(g,acciones(g,ve,A.ACTIVAR_HABILIDAD)[0])
        # Elegir «dejar» explícitamente; mantener documento público de origen.
        for _ in range(20):
            if not g.elecciones: break
            a=next((a for a in g.acciones_legales()
                    if a.tipo is A.ELEGIR_OPCION and a.eleccion=="dejar_en_castillo"),None)
            if a is not None: actuar(g,a)
            elif g.elecciones[0].tipo.value=="respuesta": actuar(g,Action.no_responder())
            else: actuar(g,g.acciones_legales()[0])
        assert g.state.jugadores[j].castillo[0] is oro
        if not propio:
            lamec=meter(V,g,k,131,Z.MANO)
            # Segundo Oro distinto; Escudo consume uno, queda oro suficiente
            # para que un falso verde de Lamec no se deba a presupuesto.
            meter(V,g,k,227,Z.RESERVA_ORO)
    if modo=="habOro":
        meter(D,g,j,1017,Z.CASTILLO)
        meter(V,g,j,227,Z.RESERVA_ORO)
    i=len(g.log.events)
    assert acciones(g,fuente,tipo),(imp,tipo,[str(a) for a in g.acciones_legales()][:16])
    actuar(g,acciones(g,fuente,tipo)[0])
    def ventana_fuente():
        return (g.elecciones and g.elecciones[0].tipo.value=="respuesta"
                and g.quien_decide()==k and g.en_curso
                and getattr(g.en_curso[-1],"uid" if tipo is A.JUGAR_CARTA else "fuente",None)==fuente.uid)
    assert llevar(g,ventana_fuente),"falta ventana diagnóstica del marco"
    if modo=="c2-a-b1":
        m=g.en_curso[-1]
        assert m.coste_b1==1 and m.coste_pagado==1,(m.coste_b1,m.coste_pagado)
    ops=acciones(g,esc)
    esperaba=medio and modo in ("c0","c1","c2-a-b1","hab1")
    assert bool(ops)==esperaba,(modo,propio,medio,[str(x) for x in ops])
    hubo_lamec=lamec is not None and bool(acciones(g,lamec,A.ACTIVAR_HABILIDAD))
    if esperaba:
        if lamec is not None:
            assert hubo_lamec
        actuar(g,ops[0])
        reabierto=False;audit=[]
        for _ in range(40):
            if not g.elecciones: break
            if g.elecciones[0].tipo.value=="respuesta":
                marco=g.en_curso[-1]
                if getattr(marco,"uid",None)==fuente.uid:
                    reabierto=True
                    assert g.prohibe_buscar_mirar_mostrar("castillo")
                    permitida=(lamec is not None and bool(acciones(g,lamec,A.ACTIVAR_HABILIDAD)))
                    audit.append({"actor":g.quien_decide(),"lamec":permitida})
                    assert not permitida,"Escudo ya vetó Mostrar, Lamec no se debe ofrecer"
                actuar(g,Action.no_responder())
            else:
                menu=g.acciones_legales()
                actuar(g,min(menu,key=lambda a:len(a.uids)))
        assert esc.zona is Z.CEMENTERIO and pago.zona is Z.ORO_PAGADO
        assert g.prohibe_buscar_mirar_mostrar("castillo")
        ev=[e.to_dict() for e in g.log.events[i:]]
        assert not any(e["tipo"] in ("accion_prevenida","anular","anulacion_aplicada","jugada_anulada") for e in ev)
        assert len([e for e in ev if e["tipo"]=="prohibir_buscar_mirar_mostrar"])==1
        vence=g.state.turno+(0 if propio else 1)
        reg=g.state.prohibiciones_buscar_mirar_mostrar[-1]
        assert reg["jugador"]==k and reg["hasta_turno_fin"]==vence,reg
        if modo=="c1":
            # En el caso propio el rival pudo pasar antes; no exigimos reabrir D.
            assert oro.zona is Z.CASTILLO and tot.zona is Z.CASTILLO, (reabierto,oro.zona,tot.zona)
            if not propio:
                assert reabierto,"debe comprobarse la nueva oferta tras el veto"
            assert fuente.zona is Z.CEMENTERIO
            assert not any(e["tipo"]=="mostrar_carta" and
                           e.get("motivo")=="activar_tenshi_z" for e in ev)
            if not propio:
                fase(g,lambda:g.state.turno==vence and g.state.tp is TP.VIGILIA_LIBRE)
                assert g.state.turno_de==k and g.prohibe_buscar_mirar_mostrar("castillo")
            fase(g,lambda:g.state.turno>vence)
            assert not g.prohibe_buscar_mirar_mostrar("castillo")
        return {"oferta":True,"actor":k,"vence":vence,
                "veto_expirado":not g.prohibe_buscar_mirar_mostrar("castillo"),
                "reanudo_D":reabierto,"reanudo_D_detalle":audit,"eventos":ev}
    try:
        g.aplicar(Action.jugar(esc.uid))
    except GameError as ex:
        rechazo=str(ex)
    else:
        raise AssertionError("La petición directa no legal se aceptó")
    assert esc.zona is Z.MANO and (pago is None or pago.zona is Z.RESERVA_ORO)
    llevar(g)
    assert not g.prohibe_buscar_mirar_mostrar("castillo")
    return {"oferta":False,"rechazo":rechazo}

def abierta():
    g=escena(0)
    e=meter(TT,g,0,4053,Z.MANO)
    oro=meter(V,g,0,227,Z.RESERVA_ORO)
    actuar(g,acciones(g,e)[0]);llevar(g)
    assert e.zona is Z.CEMENTERIO and oro.zona is Z.ORO_PAGADO
    assert g.prohibe_buscar_mirar_mostrar("mano")
    return {"abierta_previa_preservada":True}

casos={
    "Escudo-coste0":lambda:probar("c0"),
    "Escudo-coste1-rival-P0":lambda:probar("c1",1),
    "Escudo-coste1-rival-P1":lambda:probar("c1",0),
    "Escudo-coste1-propio":lambda:probar("c1",1,True),
    "Escudo-coste2-rechazado":lambda:probar("c2"),
    "Escudo-impreso2-reducido-B1-1":lambda:probar("c2-a-b1"),
    "Escudo-habilidad-impreso1":lambda:probar("hab1"),
    "Escudo-habilidad-Oro-no-es-cero":lambda:probar("habOro"),
    "Escudo-sin-un-Oro":lambda:probar("c0",medio=False),
    "Escudo-abierta-compatibilidad":abierta,
}
class EscudoEstelarTitanes(unittest.TestCase):
    def test_ventanas_costes_roles_y_reanudacion(self):
        for caso, comprobar in casos.items():
            with self.subTest(caso=caso):
                comprobar()

    def test_escudo_no_responde_a_evento_puro(self):
        g=escena(0)
        e=TT(g,1,4053,Z.MANO)
        p=V(g,1,227,Z.RESERVA_ORO)
        m=MarcoEvento(id=1,controlador=0,evento="dano_combate")
        g.en_curso.append(m)
        self.assertFalse(any(a.uid==e.uid for a in g.respuestas_legales(1,m)))
        self.assertIs(p.zona,Z.RESERVA_ORO)
        self.assertIs(e.zona,Z.MANO)

if __name__=="__main__":
    unittest.main()