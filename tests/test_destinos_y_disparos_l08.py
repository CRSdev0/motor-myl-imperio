"""Regresiones LAB: rótulo y continuidad sin cambiar el árbitro."""
from collections import Counter
import unittest
from myl.engine import Action,ActionType as A,TP,Zone as Z
from myl.agentes.contrato import SesionAgente,codificar
from tools.laboratorio_ia_doble import _familia,vista_para_actor
from tests.test_titanes_pulso_mixto import escena,poner,ofertas,aplicar
from tests.test_disparos_laboratorio_l07 import abrir,request

def ses(g,j,lab=True):
    return SesionAgente(g,j,sombra=False,laboratorio_doble=lab)
def info(g,j):
    s=ses(g,j);d=s.observar()
    assert d["tipo"]=="decision", d
    return s,d,vista_para_actor(d,1,_familia(g,d))
def visible(g,j):
    _,_,p=info(g,j)
    p.pop("solicitud")
    for x in p["opciones"]:x.pop("id")
    return p
def optar(s,v,idx):
    return request(s,v,id_manual=v["opciones"][idx]["id"])
def drenar(g,hasta):
    for _ in range(35):
        if not g.elecciones and not g.pendientes_mul:g.auto_avanzar()
        if hasta():return
        if not g.elecciones and g.state.tp in (TP.VIGILIA_LIBRE,TP.FASE_FINAL_LIBRE):return
        a=g.acciones_legales()
        if not a:
            g.auto_avanzar()
            continue
        paso=next((x for x in a if x.tipo in (A.NO_RESPONDER,A.PASAR_PRIORIDAD)),None)
        if paso is None and len(a)==1:paso=a[0]
        if paso is None and any(x.tipo is A.DECLARAR_BLOQUEO and not x.pares for x in a):
            paso=next(x for x in a if x.tipo is A.DECLARAR_BLOQUEO and not x.pares)
        assert paso is not None, (g.state.tp,[x.tipo for x in a])
        aplicar(g,paso)
    raise AssertionError("sin alcanzar ventana")
def pendiente(g,prefijo):
    return bool(g.elecciones and g.elecciones[0].clave.startswith(prefijo))
def equilibrar(g):
    g.modo_ventana_respuesta="siempre"
    for k in (0,1):
        for n in (4009,4071,4038,4066,4050,2018,4047,1048):
            poner(g,k,n,Z.CASTILLO)
        for n in (1048,2018,4071):
            poner(g,k,n,Z.MANO)
def nueva_vista_igual_con_ocultas(g,j):
    v=visible(g,j); r=g.state.jugadores[1-j]
    x,y=r.mano.pop(),r.castillo.pop()
    r.mano.insert(0,y);r.castillo.appendleft(x)
    x.zona,y.zona=Z.CASTILLO,Z.MANO
    r.castillo.rotate(2)
    assert v==visible(g,j)

class DestinoYDisparos(unittest.TestCase):
    def test_pulso_tiene_dos_destinos_y_eleccion_real_en_los_dos_lados(self):
        for j in (0,1):
            g=escena(j);equilibrar(g)
            f=poner(g,j,4046,Z.MANO);g.state.oro_de_prueba(j)
            aplicar(g,ofertas(g,f)[0])
            drenar(g,lambda:pendiente(g,"buscar:"))
            s,d,p=info(g,j);m=p["eleccion"]
            self.assertNotIn("destino_indicado",m)
            self.assertEqual(m["reparto"],{"destino_principal":"Mano","destino_resto":"Cementerio",
                "etapa":"seleccionar_nombres_distintos","nombres_distintos":True,"principal_maximo":1})
            self.assertNotIn("mano",p["jugadores_visibles"][1-j])
            self.assertEqual(ses(g,1-j).observar()["tipo"],"espera")
            nueva_vista_igual_con_ocultas(g,j)
            seleccion=set()
            for _ in range(3):
                s,d,p=info(g,j)
                m=p["eleccion"]; defs={x["ref"]:x["numero"] for x in m["candidatas"]}
                i=next(i for i,a in enumerate(d["opciones"]) if defs.get(a.get("agregar")) not in {None,*seleccion})
                seleccion.add(defs[d["opciones"][i]["agregar"]])
                self.assertEqual(optar(s,d,i)["tipo"],"aplicada")
            s,d,p=info(g,j)
            self.assertEqual(p["eleccion"]["reparto"]["etapa"],"elegir_a_mano")
            self.assertEqual(p["eleccion"]["reparto"]["destino_resto"],"Cementerio")
            self.assertEqual(len(d["opciones"]),3)
            self.assertEqual(optar(s,d,0)["tipo"],"aplicada")
            self.assertEqual(optar(s,d,0)["tipo"],"rechazada")
            p=g.state.jugadores[j]
            self.assertEqual(sum(g.db.get(c.def_id).numero in seleccion for c in p.cementerio),2)
            self.assertGreaterEqual(sum(g.db.get(c.def_id).numero in seleccion for c in p.mano),1)
    def test_el_dracul_solo_decide_si_desencadena(self):
        for j in (0,1):
            g,f=abrir(j,1091);s,d,p=info(g,j)
            self.assertEqual(p["eleccion"]["tipo"],"disparo_opcional_al_entrar")
            self.assertEqual({o["modo"] for o in p["opciones"]},{"aceptar","declinar"})
            self.assertEqual(ses(g,1-j).observar()["tipo"],"espera")
            self.assertEqual(ses(g,j,False).observar()["tipo"],"espera")
            antes=(g.rng.getstate(),len(g.state.jugadores[j].mano))
            self.assertEqual(request(s,d,"declinar")["tipo"],"aplicada")
            self.assertEqual(antes,(g.rng.getstate(),len(g.state.jugadores[j].mano)))
    def test_daikaiju_propio_dano_real_y_rechazo_de_copia_invalida(self):
        for j in (0,1):
            g=escena(j);equilibrar(g)
            f=poner(g,j,4038,Z.LINEA_DEFENSA)
            g.state.tp=TP.DECLARAR_ATAQUE
            aplicar(g,Action.atacar((f.uid,)))
            drenar(g,lambda:pendiente(g,"dano_combate:declarar_entrada:"))
            self.assertEqual(len(g.acciones_legales(j)),2)
            s,d,p=info(g,j)
            self.assertEqual(p["eleccion"]["tipo"],"disparo_opcional_al_hacer_dano")
            self.assertEqual({o["modo"] for o in p["opciones"]},{"aceptar","declinar"})
            self.assertEqual(ses(g,1-j).observar()["tipo"],"espera")
            self.assertEqual(ses(g,j,False).observar()["tipo"],"espera")
            nueva_vista_igual_con_ocultas(g,j)
            p0=g.elecciones[0]; original=p0.declaracion_dano_propio
            p0.declaracion_dano_propio=(*original[:2],"otra copia",original[-1])
            self.assertEqual(ses(g,j).observar()["tipo"],"espera")
            p0.declaracion_dano_propio=original
            s,d,p=info(g,j)
            antes=(g.rng.getstate(),tuple(len(x.castillo) for x in g.state.jugadores))
            self.assertEqual(request(s,d,"declinar")["tipo"],"aplicada")
            self.assertEqual(antes,(g.rng.getstate(),tuple(len(x.castillo) for x in g.state.jugadores)))
    def test_exarca_activa_propio_modo_y_no_brinda_reuso(self):
        for j,n in ((0,4014),(1,4024)):
            g=escena(j);equilibrar(g);f=poner(g,j,n,Z.LINEA_DEFENSA)
            poner(g,j,4071,Z.DESTIERRO);poner(g,j,4050,Z.DESTIERRO)
            antes=len(g.state.jugadores[1-j].castillo)
            s,d,p=info(g,j)
            k=next(i for i,a in enumerate(d["opciones"]) if a.get("modo")=="buscar_aliado_y_botar_por_tipos")
            self.assertEqual(optar(s,d,k)["tipo"],"aplicada")
            drenar(g,lambda:pendiente(g,"buscar:"))
            s,b,p=info(g,j)
            self.assertEqual(p["eleccion"]["destino_indicado"],"Mano")
            self.assertNotIn("reparto",p["eleccion"])
            self.assertEqual(optar(s,b,next(i for i,a in enumerate(b["opciones"]) if a["tipo"]=="elegir_carta_busqueda"))["tipo"],"aplicada")
            self.assertEqual(antes-len(g.state.jugadores[1-j].castillo),2)
            self.assertFalse(any(a.tipo is A.ACTIVAR_HABILIDAD and a.uid==f.uid for a in g.acciones_legales(j)))

if __name__=="__main__":unittest.main()
