
"""Regresión contractual del LAB: solo decisiones reales, sin fabricación de Actions."""
import json
import unittest

from myl.agentes.contrato import SesionAgente, codificar
from myl.engine import Action, ActionType as A, Zone as Z
from tests.test_titanes_pulso_mixto import escena, poner, ofertas
from tools.laboratorio_ia_doble import _familia, vista_para_actor


def partida(j):
    g=escena(j)
    g.modo_ventana_respuesta="siempre"
    for k in (0,1):
        for num in (4009,4066,4075,4286,2018,1048,4009,4066,4075,4286):
            poner(g,k,num,Z.CASTILLO)
        poner(g,k,2018,Z.MANO)
        poner(g,k,4009,Z.MANO)
        for _ in range(5):
            g.state.oro_de_prueba(k)
    return g


def observar(g,lab=True):
    j=g.quien_decide()
    s=SesionAgente(g,j,sombra=False,laboratorio_doble=lab)
    d=json.loads(s.jsonl(codificar({"v":1,"tipo":"observar"})))
    p=vista_para_actor(d,5,_familia(g,d) or "otra") if d["tipo"]=="decision" else d
    return s,d,p


def seleccionar(s,d,op):
    req={"v":1,"tipo":"elegir","id":op["id"],
         **{k:d[k] for k in ("partida","decision","revision","asiento")}}
    return json.loads(s.jsonl(codificar(req)))


def visible(g,modo):
    s,d,p=observar(g)
    opc=next((o for o in p.get("opciones",()) if o.get("modo")==modo),None)
    assert opc is not None,(modo,[o.get("modo",o["tipo"]) for o in p.get("opciones",())])
    return s,d,p,opc


def activacion(g,c):
    ops=[a for a in g.acciones_legales() if a.tipo is A.ACTIVAR_HABILIDAD and a.uid==c.uid]
    assert ops,("activación no disponible en fixture",c.uid,g.state.tp.name)
    return ops[0]


def respuestas(g):
    for _ in range(20):
        if not g.elecciones or g.elecciones[0].tipo.value!="respuesta":
            return
        g.aplicar(Action.no_responder())
    raise AssertionError("no avanzaron respuestas")


def ref(p,num,j):
    return next(c["ref"] for r in p["jugadores_visibles"] if r["asiento"]==j
                for c in r["mesa"]+r.get("mano",[])
                if str(c.get("numero","")).lstrip("0")==str(num))


def identidad_publica(p):
    return {**{k:v for k,v in p.items() if k!="partida"},
            "opciones":[{k:v for k,v in o.items() if k!="id"} for o in p.get("opciones",())]}


def ocultas_permutadas(g,p):
    j=g.quien_decide()
    r=g.state.jugadores[1-j]
    assert not g.mano_publica_de(1-j)
    x,y=r.mano[-1],r.castillo[-1]
    r.mano[-1],r.castillo[-1]=y,x
    x.zona,y.zona=Z.CASTILLO,Z.MANO
    r.castillo.rotate(2)
    assert identidad_publica(p)==identidad_publica(observar(g)[2])
    assert "mano" not in next(r for r in p["jugadores_visibles"] if r["asiento"]==1-j)


class TotemsProyeccion(unittest.TestCase):
    def test_pan_exactamente_oro_libre_y_busqueda_propia(self):
        for j in (0,1):
            with self.subTest(j=j):
                g=partida(j)
                p=poner(g,j,1212,Z.RESERVA_ORO)
                poner(g,j,2245,Z.CASTILLO)
                activacion(g,p)
                s,d,w,op=visible(g,"pan_pagar_para_buscar_y_jugar")
                ocultas_permutadas(g,w)
                self.assertEqual((op["coste_accion"],op["reduccion_oro"]),
                                 ("pagar_este_oro",1))
                self.assertEqual(op["carta"],ref(w,1212,j))
                self.assertNotIn("castillo",w)
                self.assertEqual(seleccionar(s,d,op)["tipo"],"aplicada")
                self.assertIs(p.zona,Z.ORO_PAGADO)
                respuestas(g)
                ctx=observar(g)[2].get("eleccion",{})
                self.assertEqual(ctx.get("tipo"),"buscar_castillo_propio")
                self.assertTrue(any(str(c["numero"])=="2245" for c in ctx["candidatas"]))

    def test_watson_no_filtra_tope_y_destierra_fuerza_publica(self):
        for j in (0,1):
            with self.subTest(j=j):
                g=partida(j)
                w=poner(g,j,3043,Z.LINEA_DEFENSA)
                arma=poner(g,j,3288,Z.LINEA_APOYO)
                w.armas.append(arma.uid)
                activacion(g,w)
                n=g.fuerza_efectiva(w)
                s,d,p,op=visible(g,"watson_desterrar_segun_fuerza_armada")
                ocultas_permutadas(g,p)
                self.assertIn("Fuerza",op["descripcion"])
                self.assertEqual(op["coste_base_oro"],0)
                self.assertEqual(seleccionar(s,d,op)["tipo"],"aplicada")
                if g.elecciones and g.elecciones[0].parametro=="objetivo":
                    s,d,p=observar(g)
                    r=ref(p,3043,j)
                    q=next(o for o in p["opciones"] if o.get("cartas")==[r])
                    self.assertEqual(seleccionar(s,d,q)["tipo"],"aplicada")
                respuestas(g)
                self.assertEqual(len(g.state.jugadores[1-j].destierro),n)
                self.assertFalse(any(a.tipo is A.ACTIVAR_HABILIDAD and a.uid==w.uid
                                     for a in g.acciones_legales()))

    def test_cueva_cero_o_dos_conserva_tamano(self):
        for j in (0,1):
            for n in (0,2):
                with self.subTest(j=j,n=n):
                    g=partida(j)
                    c=poner(g,j,2079,Z.LINEA_APOYO)
                    poner(g,j,1232,Z.MANO)
                    activacion(g,c)
                    s,d,p,op=visible(g,"cueva_cambiar_cartas_de_mano")
                    ocultas_permutadas(g,p)
                    self.assertEqual(seleccionar(s,d,op)["tipo"],"aplicada")
                    respuestas(g)
                    antes=len(g.state.jugadores[j].mano)
                    trazo=[]
                    for k in range(n):
                        s,d,p=observar(g)
                        q=next(o for o in p["opciones"] if len(o.get("cartas",()))==k+1)
                        trazo=q["cartas"]
                        self.assertEqual(seleccionar(s,d,q)["tipo"],"aplicada")
                    s,d,p=observar(g)
                    q=next(o for o in p["opciones"] if o.get("cartas")==trazo)
                    self.assertEqual(seleccionar(s,d,q)["tipo"],"aplicada")
                    # Permitir el selector de orden del motor, sin fabricar opciones de cable.
                    for _ in range(8):
                        if not g.elecciones:
                            break
                        ac=g.acciones_legales()
                        g.aplicar(ac[0])
                    self.assertEqual(antes,len(g.state.jugadores[j].mano))
                    self.assertFalse(any(a.tipo is A.ACTIVAR_HABILIDAD and a.uid==c.uid
                                         for a in g.acciones_legales()))

    def test_lanza_contra_habilidad_propia_o_rival(self):
        for j in (0,1):
            for dueno in (j,1-j):
                with self.subTest(activador=j,control_lanza=dueno):
                    g=partida(j)
                    d=poner(g,j,70,Z.LINEA_DEFENSA)
                    a=poner(g,dueno,235,Z.LINEA_APOYO)
                    port=d if dueno==j else poner(g,dueno,3043,Z.LINEA_DEFENSA)
                    port.armas.append(a.uid)
                    g.aplicar(activacion(g,d))
                    while g.elecciones and g.elecciones[0].tipo.value=="cartas":
                        g.aplicar(g.acciones_legales()[0])
                    for _ in range(4):
                        if g.quien_decide()==dueno:
                            break
                        g.aplicar(Action.no_responder())
                    activacion(g,a)
                    s,wire,p,op=visible(g,"lanza_cancelar_habilidad")
                    ocultas_permutadas(g,p)
                    self.assertEqual(op["carta"],ref(p,235,dueno))
                    self.assertIn("no_responder",{r["tipo"] for r in p["opciones"]})
                    self.assertEqual(seleccionar(s,wire,op)["tipo"],"aplicada")
                    self.assertIsNot(a.zona,Z.LINEA_APOYO)

    def test_lanza_robo_no_aparece_como_respuesta(self):
        for j in (0,1):
            with self.subTest(j=j):
                g=partida(j)
                a=poner(g,j,235,Z.LINEA_APOYO)
                poner(g,j,3043,Z.LINEA_DEFENSA).armas.append(a.uid)
                activacion(g,a)
                s,d,p,op=visible(g,"lanza_robar_tres")
                self.assertNotIn("lanza_cancelar_habilidad",{o.get("modo") for o in p["opciones"]})
                self.assertEqual(seleccionar(s,d,op)["tipo"],"aplicada")
                self.assertIsNot(a.zona,Z.LINEA_APOYO)

    def test_carcosa_alternativas_no_inspeccionan_mano_y_replay_publico(self):
        for j in (0,1):
            with self.subTest(j=j):
                g=partida(j)
                c=poner(g,j,2245,Z.MANO)
                monumento=poner(g,1-j,4222,Z.LINEA_APOYO)
                # Mano privada con/sin el Talismán que intercambiamos después.
                poner(g,1-j,4052,Z.CASTILLO)
                g.aplicar(ofertas(g,c)[0])
                for _ in range(10):
                    respuestas(g)
                    if g.elecciones and g.elecciones[0].clave=="carcosa_destierro_o_talisman":
                        break
                    self.assertEqual(g.elecciones[0].parametro,"declaracion_disparadores")
                    g.aplicar(max(g.acciones_legales(),key=lambda a:len(a.uids)))
                self.assertEqual({a.eleccion for a in g.acciones_legales()},{"desterrar_no_oro","mano"})
                s,d,p,op=visible(g,"carcosa_desterrar_no_oro")
                ocultas_permutadas(g,p)
                self.assertEqual(p["familia"],"modo_auditado")
                self.assertEqual({q["modo"] for q in p["opciones"]},
                                 {"carcosa_desterrar_no_oro","carcosa_mirar_mano"})
                self.assertEqual(op["carta"],ref(p,2245,j))
                self.assertEqual(seleccionar(s,d,op)["tipo"],"aplicada")
                respuestas(g)
                if g.elecciones and g.elecciones[0].tipo.value=="cartas":
                    s,d,p=observar(g)
                    r=ref(p,4222,1-j)
                    q=next(o for o in p["opciones"] if o.get("cartas")==[r])
                    self.assertEqual(seleccionar(s,d,q)["tipo"],"aplicada")
                    respuestas(g)
                self.assertIs(monumento.zona,Z.DESTIERRO)

if __name__=="__main__":
    unittest.main(verbosity=2)
