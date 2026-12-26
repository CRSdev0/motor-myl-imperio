"""Regresiones de las aclaraciones Imperio para cartas de impresiones registradas.

Mesas sintéticas de alcance reducido; las jugadas y las respuestas entran por la API.
https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/
"""
from __future__ import annotations

import unittest
from myl.engine import Action, ActionType as A, Zone as Z, TP, CardType as C
from myl.engine import continuas, GameError
from plantilla_cartas import colocar as V
from plantilla_dracula import colocar_dracula as D
from plantilla_onyria import colocar_onyria as N
from plantilla_libertadores import colocar_libertadores as L
from test_cartera_compuestas import escena

g = None
def setup(actor=0):
    global g
    g=escena(actor)
    g.modo_ventana_respuesta="solo_si_hay_respuesta"
    return g
def oro(j,n=6):
    for _ in range(n): g.state.oro_de_prueba(j)
def carta(poner,j,n,z):
    c=poner(g,j,n,z)
    if z.en_juego:
        c.turno_entrada_juego=g.state.turno-1
        g.registrar_habilidades_de(c)
    return c
def info(c):
    d=g.db.get(c.def_id)
    return {"n":d.numero,"id":d.id,"edicion":g.db.ediciones[d.edicion_id]["slug"],
            "nombre":d.nombre,"coste":d.coste_oro,"tipo":d.tipo.value,"uid":c.uid,"zona":c.zona.value}
def menu(): return g.acciones_legales()
def aplicar(a):
    assert a in menu(),(str(a),g.state.tp.name,g.quien_decide(),[str(o) for o in menu()][:12])
    g.aplicar(a)
def por(uid,tipo=None):
    return [a for a in menu() if a.uid==uid and (tipo is None or a.tipo is tipo)]
def abrir(c):
    act=por(c.uid,A.JUGAR_CARTA)
    assert act,(info(c),g.state.tp,[str(i) for i in menu()][:8])
    aplicar(next((a for a in act if not a.sin_coste),act[0]))
def jugar_tipo(tipo):
    aplicar(next(a for a in menu() if a.tipo is tipo))
def pick(c):
    aplicar(Action.elegir_cartas((c.uid,)))
def meta():
    if not g.elecciones: return {"tipo": None,"candidatas":(),"opciones":()}
    e=g.elecciones[0]
    return {"tipo":e.tipo.value,"clave":e.clave,"opciones":tuple(e.opciones),
            "candidatas":tuple(e.candidatos),"actor":e.jugador,"param":e.parametro}
def sim(reserva=(),prefer=(),hasta=None,aceptar=True):
    """"Resuelve decisiones por menú; nunca aplica una jugada que no apareció."""
    for _ in range(65):
        if hasta and hasta(): return True
        if not g.elecciones: return False
        e=g.elecciones[0]; acts=menu()
        if e.tipo.value=="respuesta":
            aplicar(Action.no_responder())
        elif e.tipo.value=="opcion":
            o=next((a for a in acts if a.tipo is A.ELEGIR_OPCION and a.eleccion in prefer),None)
            if o is None:
                o=next(a for a in acts if a.tipo is A.ELEGIR_OPCION)
            aplicar(o)
        elif e.tipo.value=="orden":
            aplicar(next(a for a in acts if a.tipo is A.ELEGIR_ORDEN))
        elif e.parametro in ("declaracion_disparadores","declaracion_salida"):
            cs=[a for a in acts if a.tipo is A.ELEGIR_CARTAS]
            assert cs,(meta(),[str(a) for a in acts])
            aplicar((max if aceptar else min)(cs,key=lambda a:len(a.uids)))
        else:
            cs=[a for a in acts if a.tipo is A.ELEGIR_CARTAS]
            assert cs,(meta(),[str(a) for a in acts])
            preferidos=[a for a in cs if any(u in reserva for u in a.uids)]
            if preferidos:
                aplicar(max(preferidos,key=lambda a:(sum(u in reserva for u in a.uids),-len(a.uids))))
            else:
                aplicar(min(cs,key=lambda a:len(a.uids)))
    raise AssertionError("drenaje acotado")
def roll_until(cond,n=100):
    for _ in range(n):
        if cond(): return
        if g.state.terminada: raise AssertionError("duelo terminó antes del punto")
        if g.elecciones:
            sim(hasta=cond)
            continue
        g.auto_avanzar()
        if cond(): return
        if g.elecciones: continue
        ac=menu()
        paso=next((x for x in ac if x.tipo in
              (A.CERRAR_VENTANA_ORO,A.CERRAR_VENTANA_FASE,A.CERRAR_VIGILIA,A.SALTAR_BATALLA,A.CERRAR_FASE_FINAL,
               A.NO_RESPONDER,A.PASAR_PRIORIDAD)),None)
        if paso is None:
            paso=next((x for x in ac if x.tipo is A.DECLARAR_BLOQUEO and not x.pares),None)
        if paso is None:
            paso=next((x for x in ac if x.tipo in (A.DESCARTAR,A.DECLARAR_ATAQUE)),None)
        assert paso,(g.state.turno,g.state.tp.name,[str(x) for x in ac][:10])
        aplicar(paso)
    raise AssertionError("no se alcanzó el punto")
def events(*todos,inicio=0,ids=()):
    return [e.to_dict() for e in g.state.log.events[inicio:] if e.tipo in todos and (
        not ids or any(uid in ids for uid in (e.datos.get("carta"),e.datos.get("objetivo"),e.datos.get("fuente"))))]



def cuervo(previene,siempre=False):
    setup()
    if siempre: g.modo_ventana_respuesta="siempre"
    c=carta(N,0,3028,Z.MANO)
    t=carta(V,1,280,Z.MANO)
    ex=carta(L,1,2018,Z.CASTILLO)
    # Modos oficiales: prevé al jugador (castillo); no al Cuervo.
    oro(0);oro(1,4)
    desde=len(g.state.jugadores[1].castillo)
    abrir(c)
    v={"fuente":info(c),"respuesta":info(t),"ofrecida":bool(por(t.uid)),
        "ventana_antes":meta()}
    if previene and por(t.uid):
        abrir(t)
        v["opciones_respuesta"]=meta()
        sim((ex.uid,),("jugador",))
    else: sim()
    v.update(destierro_defensor=len(g.state.jugadores[1].destierro),
             diferencia_castillo=desde-len(g.state.jugadores[1].castillo),
             objetivo_buscado=info(ex),destino_respuesta=t.zona.value,
             respuesta_y_exilio=events("accion_prevenida","carta_jugada","destierro_de_tope","desterrar_tope"))
    return v
def shoki(usar,siempre=False):
    setup()
    if siempre: g.modo_ventana_respuesta="siempre"
    sh=carta(L,0,2241,Z.LINEA_DEFENSA)
    v=carta(L,1,2018,Z.LINEA_DEFENSA)
    c3=carta(L,1,2003,Z.LINEA_DEFENSA)
    c4=carta(L,1,2004,Z.LINEA_DEFENSA)
    t=carta(V,1,280,Z.MANO)
    oro(1,4)
    g.state.tp=TP.DECLARAR_ATAQUE
    aplicar(Action.atacar((sh.uid,)))
    # El Paso D puede ir precedido por declaración de disparadas.
    sim(hasta=lambda:g.elecciones and g.elecciones[0].tipo.value=="respuesta")
    of=por(t.uid) if g.elecciones else []
    r={"shoki":info(sh),"oferta":bool(of),"ventana":meta(),"objeto_destruible":info(v)}
    if usar and of:
        abrir(t)
        r["opciones_vista"]=meta()
    sim((v.uid,),("jugador",))
    r.update(recargo_C3=g.recargo_disparar(1,c3),recargo_C4=g.recargo_disparar(1,c4),
             transformacion_final=t.zona.value,objetivo_final=v.zona.value,
             transiciones=events("accion_prevenida","coste_pagado","carta_jugada","destruida"))
    return r
def kwan(solo):
    setup()
    kw=carta(L,0,2212,Z.LINEA_DEFENSA)
    caro=carta(L,1,2004,Z.LINEA_DEFENSA)
    cheap=None
    if not solo:
        cheap=carta(L,1,2019,Z.LINEA_DEFENSA)
    d=next((x for x in g.db.all() if x.tipo is C.TOTEM and (x.coste_oro or 0)>3),None)
    tot=carta({"ayd_vigilantes":V,"yav_dracula":D,"libertadores":L,"onyria":N}.get(g.db.ediciones[d.edicion_id]["slug"],D),1,int(d.numero),Z.LINEA_APOYO) if d else None
    ofertas=por(kw.uid,A.ACTIVAR_HABILIDAD)
    v={"kw":info(kw),"aliado_C4":info(caro),"totem_mas_de3":info(tot) if tot else None,"ofertas":len(ofertas)}
    if ofertas:
        aplicar(ofertas[0])
        v["primer_selector"]=meta()
        v["C4_elegible"]=Action.elegir_cartas((caro.uid,)) in menu()
        if v["C4_elegible"]: pick(caro)
        elif cheap:
            v["C1_elegible"]=Action.elegir_cartas((cheap.uid,)) in menu()
            pick(cheap)
        v["segundo_selector_si_existe"]=meta()
        v["totem_mas_de3_elegible"]=Action.elegir_cartas((tot.uid,)) in menu() if tot and g.elecciones else False
        sim()
        v["finales"]=[info(c) for c in (caro,tot,cheap) if c]
    else:
        v["intento_directo"]=False
        try:
            g.aplicar(Action.habilidad(kw.uid))
        except GameError as ex:
            v["rechazo"]=str(ex)
        else:
            v["intento_directo"]=True
    return v
def jabber(activar):
    setup()
    jab=carta(N,0,3336,Z.LINEA_DEFENSA)
    sac=carta(N,0,3052,Z.LINEA_DEFENSA)
    a=carta(L,0,2018,Z.MANO)
    b=carta(L,0,2019,Z.MANO)
    p=g.state.jugadores[0]
    v={"jabber":info(jab),"sacrificio":info(sac),"a":info(a),"b":info(b),
       "antes":{"virtual":p.oro_virtual,"a":bool(por(a.uid,A.JUGAR_CARTA)),"b":bool(por(b.uid,A.JUGAR_CARTA))}}
    if activar:
        acts=por(jab.uid,A.ACTIVAR_HABILIDAD)
        assert acts
        aplicar(next(x for x in acts if x.objetivo==0))
        sim((sac.uid,))
    def creditos():
        return [(c.cantidad,c.restriccion.accion) for c in p.creditos_oro_virtual]
    v["tras_activar"]={"creditos":creditos(),"sacrificio":info(sac),"a":bool(por(a.uid,A.JUGAR_CARTA))}
    if por(a.uid,A.JUGAR_CARTA):
        abrir(a)
        sim()
    v["tras_primera"]={"creditos":creditos(),"a":info(a),"b":bool(por(b.uid,A.JUGAR_CARTA))}
    if por(b.uid,A.JUGAR_CARTA):
        abrir(b)
        sim()
    v["final"]={"creditos":creditos(),"b":info(b),"oro_fisico":len(p.reserva_oro),
                "pagos":events("coste_pagado","carta_jugada","oro_virtual_otorgado")}
    return v
def prox_oro(modo):
    setup()
    cast=carta(V,0,260,Z.MANO)
    col=carta(V,1,276,Z.MANO)
    trono=carta(V,1,25,Z.MANO)
    oro_propio=carta(L,0,2014,Z.MANO)
    por_tenshi=modo=="tenshi"
    tenshi=carta(D,1,1185,Z.MANO) if por_tenshi else None
    if por_tenshi:
        p=g.state.jugadores[1]
        p.mano.remove(trono)
        trono=carta(V,1,25,Z.CASTILLO)
    desde=g.state.turno
    oro(0,6);oro(1,4)
    r={"talisman":info(cast),"oro_oportunista":info(oro_propio),"oro_rival":info(trono),"tenshi":info(tenshi) if tenshi else None}
    if modo!="sin_hechizo":
        abrir(cast)
        sim(hasta=lambda:g.elecciones and g.elecciones[0].tipo.value=="respuesta")
        r["oferta_colapso"]=bool(por(col.uid,A.JUGAR_CARTA))
        if modo=="con_colapso":
            abrir(col)
        sim()
    r["resuelto"]={"pendientes":len(g.state.entradas_sin_habilidad),"destino":info(cast),"col":info(col)}
    # Se juega primero un Oro propio; el oponente renuncia a poner durante varios turnos.
    roll_until(lambda: g.state.tp is TP.PONER_ORO and len(por(oro_propio.uid,A.PONER_ORO))>0)
    aplicar(Action.oro(oro_propio.uid))
    sim(prefer=("robar",))
    r["oro_propio_no_consume"]=(g.state.turno,len(g.state.entradas_sin_habilidad))
    if por_tenshi:
        roll_until(lambda:g.state.turno>=desde+5 and g.state.tp is TP.VIGILIA_LIBRE and bool(por(tenshi.uid,A.JUGAR_CARTA)))
        abrir(tenshi)
        sim((trono.uid,))
    else:
        roll_until(lambda:g.state.turno>=desde+5 and g.state.tp is TP.PONER_ORO and bool(por(trono.uid,A.PONER_ORO)))
        aplicar(Action.oro(trono.uid))
        sim()
    r["primero_rival"]=dict(turno=g.state.turno, pend=len(g.state.entradas_sin_habilidad),
            silenciado=continuas.silenciada(g,trono),carta=info(trono),
            eventos=events("entra_sin_habilidad","entra_sin_habilidad_agotada","carta_jugada",
                            "efecto_disparado","robar","coste_pagado"))
    if modo != "tenshi":
        entrada_turno=g.state.turno
        roll_until(lambda:g.state.turno>=entrada_turno+1 and g.state.tp is TP.PONER_ORO)
        r["turno_siguiente"]={"turno":g.state.turno,"dueño":g.state.turno_de,"silenciado":continuas.silenciada(g,trono),"permanecio_zona":trono.zona.value}
        roll_until(lambda:g.state.turno>=entrada_turno+2 and g.state.tp is TP.PONER_ORO)
        r["turno_del_oro"]={"turno":g.state.turno,"dueño":g.state.turno_de,"silenciado":continuas.silenciada(g,trono),"permanecio_zona":trono.zona.value}
    return r
def transform_lost(opcion,desde="cem"):
    setup()
    sujeta=carta(L,1,2007,Z.LINEA_DEFENSA)
    tenshi=carta(D,0,1185,Z.CEMENTERIO)
    acabar=carta(D,0,1224,Z.MANO)
    oro(0,8)
    def e():
        return {"silencio":continuas.silenciada(g,sujeta),"zona":sujeta.zona.value,
                "habilidad_efectiva_vacia":not bool(g.state.definicion_efectiva(sujeta).habilidad),
                "tipo":g.state.tipo_efectivo(sujeta).value}
    v={"objetivo":info(sujeta),"tenshi":info(tenshi),"acabar":info(acabar),"ini":e()}
    if opcion!="no-tenshi":
        act=por(tenshi.uid,A.ACTIVAR_HABILIDAD)
        assert act
        aplicar(act[0]);sim((sujeta.uid,))
        v["tras_tenshi"]=e()
    if opcion!="solo-tenshi":
        abrir(acabar);sim((sujeta.uid,))
        v["tras_acabar"]=e()
    turno=g.state.turno
    roll_until(lambda:g.state.turno>=turno+1 and g.state.tp is TP.PONER_ORO and not g.elecciones)
    v["tras_cambio_turno"]=e()
    v["movimientos"]=[x.to_dict() for x in g.state.log.events if
        x.tipo.startswith(("convertir","perder_habilidad","mostrar")) or x.tipo in ("coste_pagado","carta_jugada")]
    return v
def preparar_credito(coste=True):
    setup()
    j=carta(N,0,3336,Z.LINEA_DEFENSA)
    sac=carta(N if coste else L,0,3052 if coste else 2004,Z.LINEA_DEFENSA)
    aplicar(next(x for x in por(j.uid,A.ACTIVAR_HABILIDAD) if x.objetivo==0))
    sim((sac.uid,))
    assert sac.zona is Z.DESTIERRO
    return g.state.jugadores[0].creditos_oro_virtual[0]


class MetaKaijuSiete(unittest.TestCase):
    def test_transformacion_cuervo_previene_los_seis_destierros_no_anula(self):
        act=cuervo(True)
        self.assertTrue(act["ofrecida"])
        self.assertEqual(act["destino_respuesta"],Z.DESTIERRO.value)
        # Solo el propio Talismán de respuesta está desterrado. El Castillo
        # pierde una carta por la búsqueda de Transformación, no seis.
        self.assertEqual(act["destierro_defensor"],1)
        self.assertEqual(act["diferencia_castillo"],1)
        self.assertTrue(any(x["tipo"]=="accion_prevenida"
                            and x["paso"]=="desterrar_tope"
                            for x in act["respuesta_y_exilio"]))
        self.assertTrue(any(x["tipo"]=="carta_jugada" and x["carta"]==act["fuente"]["uid"]
                            for x in act["respuesta_y_exilio"]))
        no=cuervo(False)
        self.assertEqual((no["destierro_defensor"],no["diferencia_castillo"]),(6,6))

    def test_transformacion_shoki_previene_el_recargo_pero_no_la_destruccion(self):
        act=shoki(True)
        self.assertTrue(act["oferta"])
        self.assertEqual((act["recargo_C3"],act["recargo_C4"]),(0,0))
        self.assertEqual(act["objetivo_final"],Z.CEMENTERIO.value)
        no=shoki(False)
        self.assertEqual((no["recargo_C3"],no["recargo_C4"]),(1,0))
        self.assertEqual(no["objetivo_final"],Z.CEMENTERIO.value)

    def test_kwanyip_puede_elegir_aliado_c4_pese_a_totem_c5_ilegal(self):
        uno=kwan(True)
        self.assertEqual(uno["ofertas"],1)
        self.assertTrue(uno["C4_elegible"])
        self.assertFalse(uno["totem_mas_de3_elegible"])
        self.assertIs(g.state.tipo_efectivo(g._buscar_instancia(uno["aliado_C4"]["uid"])),C.ARMA)
        dos=kwan(False)
        self.assertTrue(dos["C4_elegible"])
        self.assertTrue(any(info(g._buscar_instancia(uid))["n"] == "2019"
                            for uid in dos["primer_selector"]["candidatas"]))

    def test_oro_jabber_no_paga_dos_aliados_distintos(self):
        act=jabber(True)
        self.assertEqual(act["tras_activar"]["creditos"],[(2,"jugar_carta")])
        self.assertEqual(act["tras_primera"]["creditos"],[(1,"jugar_carta")])
        self.assertFalse(act["tras_primera"]["b"])
        self.assertEqual(act["final"]["b"]["zona"],Z.MANO.value)
        self.assertEqual(act["final"]["oro_fisico"],0)
        never=jabber(False)
        self.assertFalse(never["tras_activar"]["a"])


    def test_jabber_identidad_anulada_admite_exhumar_y_no_otra_copia(self):
        def montar():
            lote=preparar_credito(False)
            a=carta(V,0,277,Z.MANO)
            otra=carta(V,0,277,Z.MANO)
            victima=carta(L,1,2003,Z.LINEA_DEFENSA)
            rta=carta(D,1,1166,Z.MANO)
            oro(1,5)
            abrir(a)
            sim((victima.uid,),hasta=lambda:g.elecciones and g.elecciones[0].tipo.value=="respuesta")
            abrir(rta)
            sim((victima.uid,))
            self.assertIs(a.zona,Z.CEMENTERIO)
            return lote,a,otra,victima
        lote,a,otra,victima=montar()
        # Acabar genera además Oro libre al anularse. Una segunda copia
        # puede jugarse con ese Oro, pero no asignarle el lote ligado.
        antes=lote.cantidad
        g.aplicar(Action.jugar(otra.uid,seleccion_oro_virtual=((lote.identificador,1),)))
        sim((victima.uid,))
        self.assertEqual(lote.cantidad,antes)
        self.assertIs(otra.zona,Z.MANO)
        rechazos=events("jugada_no_realizada",ids=(otra.uid,))
        self.assertTrue(any("no es compatible" in x["motivo"] for x in rechazos))
        self.assertFalse(events("coste_pagado","carta_jugada",ids=(otra.uid,)))

        lote,a,otra,victima=montar()
        elegible=next(x for x in por(a.uid,A.JUGAR_CARTA) if x.via_exhumar)
        aplicar(elegible)
        sim((victima.uid,),prefer=(f"{lote.identificador}:1",))
        self.assertIs(a.zona,Z.DESTIERRO)
        self.assertEqual(lote.cantidad,2)

    def test_jabber_tras_entrar_y_volver_a_mano_no_reutiliza_el_lote(self):
        lote=preparar_credito()
        a=carta(L,0,2018,Z.MANO)
        subir=carta(N,1,3151,Z.MANO)
        oro(1,5)
        abrir(a)
        sim()
        self.assertIs(a.zona,Z.LINEA_DEFENSA)
        roll_until(lambda:g.state.tp is TP.GUERRA_TALISMANES and g.quien_decide()==1
                   and bool(por(subir.uid,A.JUGAR_CARTA)))
        abrir(subir)
        sim((a.uid,))
        self.assertEqual(g.state.turno,4)
        self.assertIs(a.zona,Z.MANO)
        self.assertEqual(lote.cantidad,1)
        self.assertFalse(g.puede_jugar_por_efecto(0,a)[0])

    def test_jabber_conserva_oro_fisico_para_otra_jugada(self):
        lote=preparar_credito()
        a=carta(L,0,2018,Z.MANO)
        b=carta(L,0,2019,Z.MANO)
        oro(0,1)
        abrir(a)
        sim()
        self.assertEqual(lote.cantidad,1)
        abrir(b)
        sim()
        pagos=events("coste_pagado",ids=(a.uid,b.uid))
        self.assertEqual([pag["virtual"] for pag in pagos],[1,0])
        self.assertEqual([len(pag["oros"]) for pag in pagos],[0,1])

    def test_convenir_silencio_temporal_no_anula_conversion_persistente(self):
        res=transform_lost("ambos")
        self.assertTrue(res["tras_tenshi"]["silencio"])
        self.assertTrue(res["tras_cambio_turno"]["silencio"])
        self.assertTrue(any(e["tipo"]=="convertir" for e in res["movimientos"]))
        self.assertFalse(transform_lost("solo-tenshi")["tras_cambio_turno"]["silencio"])
        self.assertTrue(transform_lost("no-tenshi")["tras_cambio_turno"]["silencio"])

    def test_supremacia_espera_y_vence_al_fin_del_turno_de_entrada(self):
        res=prox_oro("simple")
        self.assertEqual(res["oro_propio_no_consume"][1],1)
        self.assertEqual(res["primero_rival"]["turno"],9)
        self.assertTrue(res["primero_rival"]["silenciado"])
        self.assertEqual(res["primero_rival"]["pend"],0)
        self.assertFalse(res["turno_siguiente"]["silenciado"])
        normal=prox_oro("sin_hechizo")
        self.assertFalse(normal["primero_rival"]["silenciado"])
        contrapunto=prox_oro("tenshi")
        self.assertEqual(contrapunto["primero_rival"]["carta"]["zona"],Z.ORO_PAGADO.value)
        self.assertEqual(contrapunto["primero_rival"]["pend"],0)
        self.assertTrue(contrapunto["primero_rival"]["silenciado"])

    def test_hoshi_espera_el_paso_d_del_primer_totem_antes_del_segundo(self):
        setup()
        hoshi=carta(D,0,1226,Z.MANO)
        voces=carta(V,1,199,Z.MANO)
        # Dos Tótems distintos de coste <=2 en el tope, más un duplicado
        # intermedio del primero que no cuenta para completar el requisito.
        a=carta(L,0,2013,Z.CASTILLO)
        duplicado=carta(L,0,2013,Z.CASTILLO)
        b=carta(L,0,2033,Z.CASTILLO)
        top=g.state.jugadores[0].castillo
        for c in (b,duplicado,a):
            top.remove(c); top.appendleft(c)
        oro(0,7); oro(1,6)
        abrir(hoshi)
        def pendiente():
            return bool(g.elecciones and por(voces.uid,A.JUGAR_CARTA)
                        and g._marco_jugada(a.uid) is not None)
        sim(aceptar=True,hasta=pendiente)
        self.assertTrue(pendiente())
        self.assertIs(b.zona,Z.CASTILLO)
        abrir(voces)
        sim(prefer=("anular",),aceptar=True)
        self.assertIs(a.zona,Z.CEMENTERIO)
        self.assertIs(b.zona,Z.LINEA_APOYO)
        self.assertIs(duplicado.zona,Z.CASTILLO)


if __name__ == "__main__":
    unittest.main()
