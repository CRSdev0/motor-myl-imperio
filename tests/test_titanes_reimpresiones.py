"""Ajustes de reglas ya aprobados que deben alcanzar reimpresiones específicas."""
import sys
from pathlib import Path as _Path
sys.path.insert(0,str(_Path(__file__).resolve().parents[1]))

import unittest
import test_meta_siete_reparaciones as U
import test_faq_titanes_correcciones as F
from tests.plantilla_titanes import colocar_titanes as Tt
from myl.engine import Action, ActionType as A, Zone as Z
from myl.engine import continuas as C
from plantilla_cartas import colocar as V
from plantilla_dracula import colocar_dracula as D
from test_terminal_lider import ir_a_oro

def colocar_con_fision(g,j,n,z):
    return (Tt if n==4269 else V)(g,j,n,z)
def colocar_con_terminal(g,j,n,z):
    return Tt(g,j,4096,z) if n==262 else V(g,j,n,z)
def jeremiel():
    F.V=colocar_con_fision
    try:g,j,mano,sel=F.resolver_jeremiel(4269)
    finally:F.V=V
    assert j.zona is Z.LINEA_DEFENSA and not sel and g.jugador_protegido(0)
    assert all(c.zona is Z.MANO and c.controller is None for c in mano)
    return {"jeremiel":U.info(j),"manos":[U.info(c) for c in mano],"activa":g.jugador_protegido(0)}
def chakram(publica):
    F.V=colocar_con_fision
    try:r=F.resolver_chakram(4269,publica)
    finally:F.V=V
    assert r==(Z.MANO,False,False,1),r
    return {"mano_publica":publica,"zones":r[0].value,"veto":r[2],"robo_rival":r[3]}
def terminal(wayra):
    F.V=colocar_con_terminal
    try:g,t,w=F.ronda_terminal(wayra)
    finally:F.V=V
    assert t.def_id==60096 and C.silenciada(g,t)==wayra
    assert C.limite_busquedas_turno(g,0)==(None if wayra else 2)
    return {"terminal":U.info(t),"silenciada":C.silenciada(g,t),"cupo":C.limite_busquedas_turno(g,0),"oponente":U.info(w)}
def terminal_entra():
    g=U.setup(1)
    t=U.carta(Tt,0,4096,Z.MANO)
    w=U.carta(F.L,1,2097,Z.LINEA_DEFENSA)
    ir_a_oro(g,0)
    U.aplicar(Action.oro(t.uid))
    assert t.zona is Z.RESERVA_ORO and not C.silenciada(g,t)
    assert C.limite_busquedas_turno(g,0)==2
    return {"terminal":U.info(t),"oponente":U.info(w)}
def acabar(anula,desde):
    g=U.setup(0);U.oro(0,6);U.oro(1,6)
    ac=U.carta(Tt,0,4031,desde)
    mal=U.carta(D,1,1166,Z.MANO)
    t=U.carta(V,1,25,Z.RESERVA_ORO)
    c1=U.carta(V,0,25,Z.CASTILLO)
    c2=U.carta(V,0,65,Z.CASTILLO)
    p=g.state.jugadores[0]
    for x in (c2,c1):
        p.castillo.remove(x);p.castillo.appendleft(x)
    antes=(len(p.castillo),p.oro_virtual)
    U.aplicar(next(a for a in U.por(ac.uid,A.JUGAR_CARTA)
                   if a.via_exhumar==(desde is Z.CEMENTERIO) and not a.sin_coste))
    U.sim(hasta=lambda:bool(U.por(mal.uid,A.JUGAR_CARTA)))
    assert U.por(mal.uid,A.JUGAR_CARTA),"Malocchio no está ofrecido"
    if anula:U.aplicar(U.por(mal.uid,A.JUGAR_CARTA)[0])
    U.sim((t.uid,c1.uid,c2.uid),aceptar=True)
    desc=antes[0]-len(p.castillo);oro=p.oro_virtual-antes[1]
    if anula:
        assert (desc,oro)==(1,1), (desc,oro)
        assert len([e for e in U.events("robar") if e["jugador"]==0])==1
    else:
        assert oro==0 and c1.zona is Z.MANO and c2.zona is Z.MANO
    return {"acabar":U.info(ac),"desde":desde.value,"anulado":anula,"castillo_menos":desc,"oro_virtual_generado":oro}
def transformacion(n):
    def carta(g,j,num,z):return Tt(g,j,n,z) if num==280 else V(g,j,num,z)
    U.V=carta
    try:r=U.cuervo(True)
    finally:U.V=V
    assert r["ofrecida"] and r["destierro_defensor"]==1 and r["diferencia_castillo"]==1,r
    return r
fs={"Fision-4269-Jeremiel":jeremiel,
    "Fision-4269-Chakram-privada":lambda:chakram(False),
    "Fision-4269-Chakram-publica":lambda:chakram(True),
    "Terminal-4096-entrada":terminal_entra,
    "Terminal-4096-agrupacion-con-Wayra":lambda:terminal(True),
    "Terminal-4096-agrupacion-sin-Wayra":lambda:terminal(False),
    "Acabar-4031-anulado-Mano":lambda:acabar(True,Z.MANO),
    "Acabar-4031-anulado-Exhumar":lambda:acabar(True,Z.CEMENTERIO),
    "Acabar-4031-sin-anular":lambda:acabar(False,Z.MANO)}
for n in (4001,4027,4302):fs[f"Transformacion-{n}-Cuervo"]=lambda n=n:transformacion(n)
class ReimpresionesTitanes(unittest.TestCase):
    def test_reglas_ya_aprobadas_en_impresiones_titanes(self):
        for nombre, prueba in fs.items():
            with self.subTest(caso=nombre):
                prueba()


if __name__ == "__main__":
    unittest.main()
