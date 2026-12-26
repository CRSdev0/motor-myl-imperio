"""Peaje y diferido de Fisión Titanes #4269 con cartas reales en las ventanas efectivas."""
import test_meta_siete_reparaciones as U
import test_faq_titanes_correcciones as F
from tests.plantilla_titanes import colocar_titanes as Tc
from plantilla_cartas import colocar as V
L=F.L
from myl.engine import Action,ActionType as A,Zone as Z,TP

def escena(objetivo_primero=False):
    anticipada=[]
    def insertar(g,j,n,z):
        if n==4269:
            if objetivo_primero:
                anticipada.append(U.carta(Tc,0,4044,Z.LINEA_DEFENSA))
            return Tc(g,j,n,z)
        return V(g,j,n,z)
    F.V=insertar
    try:
        g=F.mesa_fision(4269)
        return (g,anticipada[0]) if objetivo_primero else g
    finally:
        F.V=V

def paga_aniquilar(decision):
    g,objetivo=escena(objetivo_primero=True)
    atq=U.carta(L,1,2018,Z.LINEA_DEFENSA)
    fuente=U.carta(Tc,1,4051,Z.MANO)
    extra=U.carta(L,1,2019,Z.MANO) if decision!="sin_mano" else None
    U.roll_until(lambda:g.state.tp is TP.DECLARAR_ATAQUE)
    U.aplicar(Action.atacar((atq.uid,)))
    U.roll_until(lambda:g.state.tp is TP.DECLARAR_BLOQUEO)
    U.aplicar(next(x for x in U.menu() if x.tipo is A.DECLARAR_BLOQUEO and not x.pares))
    U.roll_until(lambda:g.state.tp is TP.GUERRA_TALISMANES and g.quien_decide()==1)
    desde=len(g.log.events); antes_objetivo=objetivo.zona
    actos=U.por(fuente.uid,A.JUGAR_CARTA)
    if actos:
        U.aplicar(next((x for x in actos if getattr(x,"modo_talisman",None)=="destruir"),actos[0]))
    previo=U.sim((objetivo.uid,),("destruir",),hasta=lambda:g.elecciones and
               g.elecciones[0].clave.startswith("fision_peaje:"),aceptar=True)
    evidencia={"decision":decision,"objetivo":U.info(objetivo),"fuente":U.info(fuente),
       "ofertas":[str(a) for a in actos],"antes_decidir":U.meta(),"pause":previo,"eventos_iniciales":[e.to_dict() for e in g.log.events[desde:]]}
    if previo:
        assert extra is not None and extra.uid in g.elecciones[0].candidatos
        assert g.elecciones[0].privada and not g.elecciones_para(0)
        U.aplicar(Action.elegir_cartas((extra.uid,) if decision=="paga" else ()))
    U.sim(aceptar=False)
    ev=[e.to_dict() for e in g.log.events[desde:]]
    evidencia["despues"]={"objetivo":U.info(objetivo),"fuente":U.info(fuente),
        "extra":U.info(extra) if extra is not None else None,"eventos":ev}
    esperado=(previo if decision!="sin_mano" else not previo) and (
       objetivo.zona is (Z.CEMENTERIO if decision=="paga" else antes_objetivo))
    if decision=="paga": esperado=esperado and extra.zona is Z.DESTIERRO
    if decision=="declina": esperado=esperado and extra.zona is Z.MANO
    return esperado,evidencia
def diferida(modo):
    g=escena()
    o=U.carta(Tc,1,4044,Z.LINEA_DEFENSA)
    p=g.state.jugadores[0]
    U.roll_until(lambda:bool(g.elecciones and "fision_nuclear_barajar_o_robar" in g.elecciones[0].clave))
    assert g.state.turno_de==1 and g.quien_decide()==0
    n=len(p.castillo);i=len(g.log.events); m0=U.meta(); zona_pre=o.zona
    U.aplicar(Action.elegir_opcion(modo))
    U.sim((o.uid,),aceptar=True)
    esperado=o.zona is (Z.CASTILLO if modo=="barajar" else zona_pre)
    if modo=="robar": esperado=esperado and n-len(p.castillo)==2
    return esperado,{"modo":modo,"ventana":m0,"objetivo":U.info(o),"delta_castillo":n-len(p.castillo),
          "eventos":[e.to_dict() for e in g.log.events[i:]]}
