"""Una busqueda con dos tipos, controles de coste y respuesta, cartas impresas."""
import unittest
from myl.engine import Action,ActionType as A,GameError,Zone as Z,CardType as CT
from tests.test_titanes_pulso_mixto import escena,poner,aplicar,ofertas
from tests.test_sublote_titanes_f3e import _en_vigilia


def c2(j,caso):
    b=1-j
    g=escena(j);g.modo_ventana_respuesta="siempre"
    k=poner(g,j,4075,Z.MANO)
    tipos={}
    for lado in (0,1):
        for _ in range(3):g.state.oro_de_prueba(lado)
        for _ in range(12):poner(g,lado,4286,Z.CASTILLO)
    def buscar_real(tipo,minimo):
        for d in sorted(g.db.all(),key=lambda d:d.id):
            n=int(d.numero) if str(d.numero).isdigit() else 0
            if not (4000 <= n <= 4309 and n not in (4075,4269,4046) and d.tipo is tipo
                   and type(d.coste_oro) is int and (d.coste_oro>=2 if minimo else d.coste_oro<2)):
                continue
            pr=g.habilidades.get(d.id)
            if pr is not None and (pr.get("completo_carta") is True or pr.get("completo") is True):
                return n
        raise AssertionError(("sin carta real",tipo,minimo))
    aid=buscar_real(CT.ALIADO,True)
    tid=buscar_real(CT.TALISMAN,True)
    aj=poner(g,j,aid,Z.CASTILLO); duplicado=poner(g,j,aid,Z.CASTILLO)
    tj=None
    if caso!="solo_aliado":
        tj=poner(g,j,tid,Z.CASTILLO)
    bajo_a=poner(g,j,buscar_real(CT.ALIADO,False),Z.CASTILLO)
    bajo_t=poner(g,j,buscar_real(CT.TALISMAN,False),Z.CASTILLO)
    col=poner(g,b,4052,Z.MANO) if caso in ("col_oro","col_alterno") else None
    pago=poner(g,b,4071,Z.MANO) if col is not None else None
    n_reserva=len(g.state.jugadores[b].reserva_oro)
    inicio=len(g.log.events)
    aplicar(g,ofertas(g,k)[0])
    opciones=[];pago_aplicado=False;controles_tipo=0;despues_pagos=None
    elegidas=set() if caso in ("fallo","declina") else {aj.uid}
    if caso not in ("fallo","declina","solo_aliado"):
        elegidas.add(tj.uid)
    for _ in range(30):
        if not g.elecciones:break
        p=g.elecciones[0];menu=g.acciones_legales()
        if p.tipo.value=="respuesta":
            rs=ofertas(g,col) if col is not None and g.quien_decide()==b else []
            if rs and not pago_aplicado:
                if caso=="col_oro":
                    a=next(x for x in rs if not x.sin_coste)
                else:
                    a=next(x for x in rs if x.sin_coste and pago.uid in x.uids)
                aplicar(g,a);pago_aplicado=True
            else:aplicar(g,Action.no_responder())
            continue
        if p.parametro=="declaracion_disparadores":
            aplicar(g,Action.elegir_cartas(() if caso=="declina" else p.candidatos))
            continue
        assert p.tipo.value=="cartas" and p.clave.startswith("buscar")
        assert bajo_a.uid not in p.candidatos and bajo_t.uid not in p.candidatos
        actual=set(p.eleccion_uids)
        if not actual:opciones.append(p.maximo)
        if actual=={aj.uid} and p.maximo>1:
            falsa=Action.elegir_cartas(tuple(sorted((aj.uid,duplicado.uid))))
            assert falsa not in menu
            try:g.aplicar(falsa)
            except GameError:controles_tipo+=1
            else:raise AssertionError("Candidatos de un tipo duplicados")
        acciones=[a for a in menu if a.tipo is A.ELEGIR_CARTAS]
        prop=next((a for a in acciones if len(a.uids)>len(actual) and set(a.uids)<=elegidas),None)
        if prop is None:prop=next(x for x in acciones if set(x.uids)==actual)
        aplicar(g,prop)
    else:
        raise AssertionError("bucle de elecciones")
    ev=g.log.events[inicio:]
    reto={"asiento":j,"caso":caso,"aliado":aid,"talisman":tid,
          "mezclas":sum(e.tipo=="barajar_castillo" and e.datos.get("razon")=="buscar" for e in ev),
          "resueltos":sum(e.tipo=="buscar_resuelto" for e in ev),
          "a_mano":sum(x is not None and x.zona is Z.MANO for x in (aj,tj)),
          "inicios":opciones,"control_tipo":controles_tipo,"colapso":pago_aplicado,
          "robos_b":sum(e.tipo=="robar" and e.jugador==b for e in ev),
          "oro_B_reserva_usado":n_reserva-len(g.state.jugadores[b].reserva_oro),
          "alterna_desterrada":pago is not None and pago.zona is Z.DESTIERRO}
    return reto

class KillbirdBusquedaUna(unittest.TestCase):
    def test_una_busqueda_un_ejemplar_de_cada_tipo(self):
        for j in (0,1):
            r=c2(j,"dos")
            self.assertEqual((r["inicios"],r["mezclas"],r["a_mano"],r["resueltos"]),([2],1,2,1))
            self.assertEqual(r["control_tipo"],1)

    def test_fallar_o_aceptar_un_tipo_no_abre_segunda_busqueda(self):
        for caso,n in (("solo_aliado",1),("fallo",0),("declina",0)):
            r=c2(0,caso)
            self.assertEqual(r["a_mano"],n)
            self.assertEqual(r["mezclas"],0 if caso=="declina" else 1)
    def test_colapso_conserva_pagos_y_robo(self):
        for j in (0,1):
            for caso in ("col_oro","col_alterno"):
                r=c2(j,caso)
                self.assertTrue(r["colapso"])
                self.assertEqual((r["robos_b"],r["mezclas"],r["a_mano"]),(1,0,0))
                self.assertEqual(r["alterna_desterrada"],caso=="col_alterno")
                self.assertEqual(r["oro_B_reserva_usado"],int(caso=="col_oro"))
