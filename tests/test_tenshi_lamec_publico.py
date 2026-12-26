"""Tenshi × Lamec, pruebas de evidencia pública por ambas zonas y tres impresiones."""
import unittest
from tests.plantilla_titanes import colocar_titanes as TT
from myl.engine import Action, ActionType as A, Zone as Z, TP, GameError, CardType
from myl.engine import continuas as C
import test_meta_siete_reparaciones as U
from test_terminal_lider import ir_a_oro
from plantilla_cartas import colocar as V
from plantilla_dracula import colocar_dracula as D
from plantilla_libertadores import colocar_libertadores as L
from plantilla_onyria import colocar_onyria as N

g=None
def setup(j,siempre=False):
    global g
    g=U.setup(j)
    if siempre:
        g.modo_ventana_respuesta="siempre"
    return g
def carta(b,j,n,z):
    return U.carta(b,j,n,z)
def info(c):
    return U.info(c)|{"dueno":c.owner,"controlador":c.controller,"copia":c.identidad_copia}
def top(j,*cs):
    d=g.state.jugadores[j].castillo
    for c in reversed(cs):
        d.remove(c);d.appendleft(c)
def vig(j):
    ir_a_oro(g,j)
    U.aplicar(Action(A.CERRAR_VENTANA_ORO))
    U.roll_until(lambda:g.state.turno_de==j and g.state.tp is TP.VIGILIA_LIBRE and not g.elecciones)
def oferta(c):
    return [a for a in U.por(c.uid,A.JUGAR_CARTA)]
def accion(a):
    return U.aplicar(a)
def act(c):
    opts=U.por(c.uid,A.ACTIVAR_HABILIDAD)
    assert opts,(info(c),g.state.tp.name,U.meta(),[str(x) for x in U.menu()])
    accion(opts[0])


IMP={279:V,1185:D,4050:TT}

def probar(num,zona,modo,lado=0):
    g=setup(lado)
    j,k=lado,1-lado
    sup=(modo=="supremacia")
    if sup:
        j,k=1-lado,lado
        U.oro(k,6)
        suprema=carta(V,k,260,Z.MANO)
        U.abrir(suprema);U.sim(aceptar=True)
        assert len(g.state.entradas_sin_habilidad)==1
        vig(j)
    U.oro(j,7)
    lamec=carta(V,k,131,zona)
    oro_pago=carta(V,k,227,Z.RESERVA_ORO) if modo!="sin_pago" else None
    oro=carta(V,j,25,Z.CASTILLO)
    tot=carta(D,j,1226,Z.CASTILLO)
    segunda=carta(V,j,65,Z.CASTILLO)
    tenshi=carta(IMP[num],j,num,Z.MANO)
    top(j,oro,tot,segunda)
    if modo=="tope_publico_no_oro":
        top(j,tot,oro,segunda)
    marcas=[]
    if modo!="oculto":
        veela=carta(N,j,3266,Z.LINEA_DEFENSA)
        i=len(g.log.events)
        act(veela)
        U.sim(prefer=("dejar_en_castillo",),aceptar=True)
        revela=tot if modo=="tope_publico_no_oro" else oro
        assert g.state.jugadores[j].castillo[0] is revela
        marcas=[e.to_dict() for e in g.log.events[i:] if e.tipo=="mostrar_carta"
                and e.datos.get("uid")==revela.uid and e.datos.get("publica")
                and set(e.datos.get("destinatarios",()))=={0,1}]
        assert len(marcas) == 1, "Veela debe certificar una identidad a ambos"
        if modo=="mezcla_top_igual":
            # Control blanco: una mezcla real con la misma identidad aún
            # en la posición 0. No fingimos que este escenario fue una partida;
            # se reduce el Castillo a una carta para ejercitar el invalidante.
            castillo=g.state.jugadores[j].castillo
            castillo.clear()
            castillo.append(oro)
            g.state.barajar_castillo(j,g.rng,razon="sonda_certificado")
            assert castillo[0] is oro
    i=len(g.log.events)
    U.abrir(tenshi)
    menu=[]
    usado=False
    def detener():
        if not g.elecciones or g.elecciones[0].tipo.value!="respuesta":
            return False
        rs=U.por(lamec.uid,A.ACTIVAR_HABILIDAD) if g.quien_decide()==k else []
        menu.append({"actor":g.quien_decide(),"clave":g.elecciones[0].clave,"lamec":[str(a) for a in rs]})
        return bool(rs) and not usado
    hubo=U.sim((oro.uid,tot.uid),hasta=detener,aceptar=True)
    espera=modo in ("publico","supremacia","declina")
    assert hubo==espera,("oferta Lamec vs evidencia pública",modo,menu)
    if hubo:
        if modo=="declina":
            accion(Action.no_responder())
        else:
            accion(U.por(lamec.uid,A.ACTIVAR_HABILIDAD)[0]);usado=True
        U.sim((oro.uid,tot.uid),aceptar=True)
    antes_siguiente=len(g.state.entradas_sin_habilidad)
    foto={"oro":info(oro),"totem":info(tot),"lamec":info(lamec),
          "pago":info(oro_pago) if oro_pago else None,"n_supremacia":antes_siguiente}
    if usado:
        pagos=[e.datos for e in g.log.events[i:]
               if e.tipo=="coste_pagado" and e.jugador==k]
        assert lamec.zona is Z.DESTIERRO and len(pagos)==1, (foto,pagos)
        assert pagos[0]["coste"]==1 and pagos[0]["virtual"]==0, pagos
        assert len(pagos[0]["oros"])==1 and any(
            x.uid==pagos[0]["oros"][0] for x in g.state.jugadores[k].oro_pagado
        ), pagos
        if not sup:
            assert oro_pago.zona is Z.ORO_PAGADO, foto
        assert oro.zona is Z.CASTILLO and tot.zona is Z.MANO and segunda.zona is Z.CASTILLO, foto
        ev=[e.to_dict() for e in g.log.events[i:] if e.tipo=="accion_prevenida"]
        assert any(e.get("evento")=="oro_puesto_en_juego" for e in ev),ev
    elif modo!="mezcla_top_igual":
        assert oro.zona is Z.ORO_PAGADO and tot.zona is Z.MANO, foto
        assert lamec.zona is zona and (oro_pago is None or oro_pago.zona is Z.RESERVA_ORO), foto
    confirmacion=None
    if sup:
        assert antes_siguiente==1, "prevenir el Oro no consume la marca de Supremacía"
        nuevo=carta(IMP[num],j,num,Z.MANO)
        o_siguiente=carta(V,j,25,Z.CASTILLO)
        t_siguiente=carta(D,j,1226,Z.CASTILLO)
        top(j,o_siguiente,t_siguiente)
        U.abrir(nuevo);U.sim((o_siguiente.uid,t_siguiente.uid),aceptar=True)
        assert o_siguiente.zona is Z.ORO_PAGADO and C.silenciada(g,o_siguiente)
        assert t_siguiente.zona is Z.MANO and not g.state.entradas_sin_habilidad
        confirmacion={"oro":info(o_siguiente),"silenciada":C.silenciada(g,o_siguiente)}
    return {"fuente":info(tenshi),"lado":j,"veela":marcas,"hubo_oferta":hubo,
            "uso_lamec":usado,"ventanas":menu,"resultado":foto,"siguiente":confirmacion,
            "eventos":[e.to_dict() for e in g.log.events[i:] if e.tipo in
                ("accion_prevenida","mover","coste_pagado","mostrar_carta","mostrar_resuelto","carta_jugada")]}

class TestTenshiLamecPublico(unittest.TestCase):
    def test_impresiones_pagos_y_certificado_no_anticipan_mazo_oculto(self):
        for ix,num in enumerate(IMP):
            for zona in (Z.MANO,Z.CEMENTERIO):
                with self.subTest(numero=num,zona=zona):
                    probar(num,zona,"publico",ix%2)
            for modo in ("oculto","sin_pago","declina","tope_publico_no_oro","mezcla_top_igual"):
                with self.subTest(numero=num,modo=modo):
                    probar(num,Z.MANO,modo,ix%2)

    def test_prevenir_oro_no_consume_supremacia_y_otro_tipo_si_avanza(self):
        probar(4050,Z.CEMENTERIO,"supremacia")

if __name__=="__main__":
    unittest.main()