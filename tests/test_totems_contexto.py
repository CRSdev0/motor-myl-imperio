"""Regresion del cable LAB: contexto, confirmacion y no fuga entre asientos."""
import json
import unittest

from myl.agentes.contrato import SesionAgente, codificar
from myl.engine import Action, ActionType as A, TP, Zone as Z
from myl.engine.efectos import aplicar_programa
from tools.laboratorio_ia_doble import vista_para_actor
from tests.test_titanes_pulso_mixto import escena, poner


def contexto(g):
    j = g.quien_decide()
    s = SesionAgente(g, j, sombra=False, laboratorio_doble=True)
    o = json.loads(s.jsonl('{"v":1,"tipo":"observar"}'))
    assert o["tipo"] == "decision", o
    return s, o, vista_para_actor(o, 1, "seleccion")


def aplicar_id(s, o, ficha):
    orden = {"v": 1, "tipo": "elegir", "id": ficha["id"]}
    orden.update({x: o[x] for x in ("partida","asiento","revision","decision")})
    r = json.loads(s.jsonl(codificar(orden)))
    assert r["tipo"] != "rechazada", r


def escenario(j):
    g=escena(j)
    g.modo_ventana_respuesta="siempre"
    for asiento in (0,1):
        for _ in range(8):
            poner(g,asiento,2001,Z.CASTILLO)
    return g


def hasta(g, predicado, *, aceptar=True):
    for _ in range(22):
        if g.elecciones and predicado(g.elecciones[0]):
            return g.elecciones[0]
        if not g.elecciones:
            break
        aa=g.acciones_legales()
        if g.elecciones[0].tipo.value=="respuesta":
            a=Action.no_responder()
        else:
            a=(max if aceptar else min)(aa,key=lambda a:len(a.uids))
        g.aplicar(a)
    raise AssertionError([(p.clave,p.tipo.value) for p in g.elecciones])


class TestTotemsContexto(unittest.TestCase):
    def test_oros_publicos_sin_filtrar_mano_ni_castillo_ambos_asientos(self):
        def vista(j, secretos):
            g=escenario(j)
            poner(g, j, 1229, Z.RESERVA_ORO)
            poner(g, 1-j, 1229, Z.RESERVA_ORO)
            poner(g, 1-j, 1212, Z.ORO_PAGADO)
            poner(g, 1-j, secretos[0], Z.MANO)
            poner(g, 1-j, secretos[1], Z.CASTILLO)
            _,_,p=contexto(g)
            r=next(x for x in p["jugadores_visibles"] if x["asiento"]==1-j)
            self.assertNotIn("mano",r)
            self.assertEqual({(a["zona"],int(a["numero"])) for a in r["mesa"]},
                             {("Reserva de Oro",1229),("Oro Pagado",1212)})
            self.assertEqual(r["oros_publicos"], {"Reserva de Oro":1,"Oro Pagado":1})
            return r
        for j in (0,1):
            with self.subTest(asiento=j):
                self.assertEqual(vista(j,(3043,2079)),vista(j,(1084,1070)))

    def test_tamales_marcar_confirmar_y_llegar_al_maximo_ambos_asientos(self):
        for j in (0,1):
            with self.subTest(asiento=j):
                g=escenario(j)
                g.state.tp=TP.FASE_FINAL_LIBRE
                tamales=poner(g,j,1229,Z.ORO_PAGADO)
                for a,n in ((j,3043),(j,2079),(1-j,1070),(1-j,1084)):
                    poner(g,a,n,Z.CEMENTERIO)
                # Programa impreso registrado de Tamales, sin tener que fabricar
                # propuestas: la API construye los conjuntos y la transicion.
                programa=g.habilidades[tamales.def_id]["programa"][0]["pasos"]
                aplicar_programa(g,programa,j,fuente=tamales)
                s,o,p=contexto(g)
                self.assertEqual(p["eleccion"]["operacion"],"barajar_en_castillo_del_dueno")
                self.assertIn("elegir_cero",{x.get("paso_seleccion") for x in p["opciones"]})
                a=next(x for x in p["opciones"] if x.get("paso_seleccion")=="marcar")
                ref=a["agregar"]
                aplicar_id(s,o,a)
                self.assertEqual(sum(len(k.cementerio) for k in g.state.jugadores),4)
                s,o,p=contexto(g)
                self.assertEqual(p["eleccion"]["seleccionadas"],[ref])
                aplicar_id(s,o,next(x for x in p["opciones"] if x.get("paso_seleccion")=="marcar"))
                s,o,p=contexto(g)
                self.assertEqual({x["paso_seleccion"] for x in p["opciones"]},
                                 {"agregar_y_confirmar","confirmar"})
                aplicar_id(s,o,next(x for x in p["opciones"] if x["paso_seleccion"]=="confirmar"))
                self.assertEqual(sum(len(k.cementerio) for k in g.state.jugadores),2)

    def test_akari_y_kingstead_contexto_ancorado_a_la_jugada_real(self):
        for j in (0,1):
            for n,operacion in ((4043,"desterrar_carta_oponente_que_no_sea_oro"),
                                (1084,"convertir_mismo_tipo_sin_habilidad")):
                with self.subTest(asiento=j, carta=n):
                    g=escenario(j)
                    fuente=poner(g,j,n,Z.MANO)
                    poner(g,1-j,1070,Z.LINEA_DEFENSA)
                    poner(g,1-j,1084,Z.LINEA_APOYO)
                    for _ in range(3):
                        g.state.oro_de_prueba(j)
                    a=next(a for a in g.acciones_legales() if a.tipo is A.JUGAR_CARTA and a.uid==fuente.uid)
                    g.aplicar(a)
                    hasta(g,lambda p:p.parametro=="objetivo")
                    s,o,p=contexto(g)
                    self.assertEqual(p["eleccion"]["operacion"],operacion)
                    ref=p["eleccion"]["fuente"]
                    self.assertTrue(any(a["ref"]==ref and int(a["numero"])==n
                        for x in p["jugadores_visibles"] for a in x["mesa"]))
                    self.assertNotIn("mano",next(x for x in p["jugadores_visibles"] if x["asiento"]!=j))

    def test_tempilcahue_modo_publico_al_responder_ambos_asientos(self):
        for j in (0,1):
            for modo in ("buscar","barajar"):
                with self.subTest(asiento=j, modo=modo):
                    g=escenario(j)
                    tal=poner(g,j,2011,Z.MANO)
                    poner(g,1-j,4052,Z.MANO)
                    poner(g,1-j,1070,Z.MANO)
                    for _ in range(3):
                        g.state.oro_de_prueba(j)
                    poner(g,j,2079,Z.CEMENTERIO)
                    g.aplicar(next(a for a in g.acciones_legales() if a.tipo is A.JUGAR_CARTA and a.uid==tal.uid))
                    hasta(g,lambda p:p.tipo.value=="opcion")
                    self.assertTrue(any(a.eleccion==modo for a in g.acciones_legales()))
                    g.aplicar(next(a for a in g.acciones_legales() if a.eleccion==modo))
                    hasta(g,lambda p:p.tipo.value=="respuesta" and p.jugador==1-j)
                    _,_,p=contexto(g)
                    self.assertEqual(p["responde_a"]["modo"],modo)
                    self.assertNotIn("mano",next(x for x in p["jugadores_visibles"] if x["asiento"]==j))
