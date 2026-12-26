"""Exact Malevolente 3321 response alternatives against Cruzar Bosque #3313.
Two modes and no-target negative; native response ticket versus strict.
"""
import unittest
from test_auditoria_onyria_dhampir_eistibus_v1 import (Caso,escena,poner,actos,elegir,abrir,invalida,act,route,resp,Action,A,Z,TP,N,TT,E,S)
from myl.engine.marcos import MarcoJugada,MarcoHabilidad
def test(j,mode):
    r=1-j;g=escena(r,oro=7,otro=5);c=poner(j,3321,Z.LINEA_DEFENSA,N);t=poner(r,3313,Z.MANO,N);obj=poner(j,3055,Z.LINEA_DEFENSA,N)
    abrir(g,t)
    yes=mode!="sin_blanco"
    route(g,prefs=(obj.uid,) if yes else (),modes=("subir_rival" if yes else "destruir_dos",),before=lambda q:isinstance(resp(q),MarcoJugada) and resp(q).uid==t.uid and q.quien_decide()==j,cap=55)
    if not isinstance(resp(g),MarcoJugada) or resp(g).uid!=t.uid:return {"D_origen":False}
    aa=actos(g,c.uid,A.ACTIVAR_HABILIDAD);acts=g._activadas_de(c)
    ids={acts[0 if a.objetivo is None else a.objetivo].get("opcion"):a for a in aa}
    s=S(g,j);o=s.observar();d=s._decision()
    matching={k:[x for x in o.get("opciones",[]) if d.opciones.get(x["id"])==a] for k,a in ids.items()}
    out={"D_origen":True,"modos":sorted(ids),"paridad":all(len(x)==1 for x in matching.values()),
         "prevenir_visible":len(matching.get("prevenir_salida",[]))==1,"anular_visible":len(matching.get("anular_talisman",[]))==1}
    if not yes:
        route(g,cap=65);out["resolucion"]=obj.zona.en_juego;return out
    choice=ids.get(mode)
    if choice is None:return out
    out["ticket"]=elegir(g,choice)
    route(g,prefs=(obj.uid,t.uid),before=lambda q:isinstance(resp(q),MarcoHabilidad) and resp(q).fuente==c.uid and q.quien_decide()==r,cap=55)
    out.update(D=isinstance(resp(g),MarcoHabilidad) and resp(g).fuente==c.uid,pago=c.zona is Z.DESTIERRO)
    route(g,cap=65)
    out.update(resolucion=obj.zona.en_juego,anulada=any(e.tipo=="jugada_anulada" and e.datos.get("carta")==t.uid for e in g.log.events))
    return out
cases=[]
for j in (0,1):
 for m in ("anular_talisman","prevenir_salida","sin_blanco"):
    e={"D_origen":True,"modos":["anular_talisman"] if m=="sin_blanco" else ["anular_talisman","prevenir_salida"],"paridad":True,
       "anular_visible":True,"prevenir_visible":m!="sin_blanco","resolucion":True}
    if m!="sin_blanco":e.update(ticket=True,D=True,pago=True,anulada=m=="anular_talisman")
    cases.append(Caso(f"ONY-MALEVO3321-{m}-J{j}",3321,"O3321/activadas/0, D real Cruzar Bosque y segundo modo","Texto impreso; A/D/E y acción prevenible exacta",e,lambda j=j,m=m:test(j,m),familia="ui_malevolente_respuesta"))
assert len(cases)==6
class MalevolentePrevencionTest(unittest.TestCase):
    def test_respuesta_publica(self):
        for case in cases:
            with self.subTest(id=case.identificador):
                got=case.ejecutar()
                self.assertEqual({k:got.get(k) for k in case.esperado},case.esperado)
if __name__=="__main__":unittest.main()