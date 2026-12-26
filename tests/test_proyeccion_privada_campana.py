"""Pruebas de autorización para la proyección, usando efectos reales del motor."""
import re
import unittest

from myl.agentes.contrato import SesionAgente,codificar
from myl.engine import Action,ActionType as A,Zone as Z
from tests.test_contrato_agentes import llamada,instantanea,preparar_ataque
from tests.test_titanes_pulso_mixto import escena,poner
from tools import laboratorio_ia_doble as L

def ses(g,j,lab=True):
    return SesionAgente(g,j,sombra=False,laboratorio_doble=lab)

def paquete(g,j):
    o=ses(g,j).observar()
    q=L.vista_para_actor(o,1,L._familia(g,o))
    for a in q["opciones"]: a.pop("id")
    return q

class EleccionesCampana(unittest.TestCase):
    def abrir_pulso(self,j):
        g=escena(j)
        g.modo_ventana_respuesta="siempre"
        pulso=poner(g,j,4046,Z.MANO)
        poner(g,j,227,Z.RESERVA_ORO)
        propias=[poner(g,j,n,Z.CASTILLO) for n in (4009,4009,4066,4075,4286)]
        rivales=[poner(g,1-j,n,Z.CASTILLO) for n in (4286,4142,4250)]
        oculta=poner(g,1-j,4052,Z.MANO)
        g.aplicar(next(a for a in g.acciones_legales() if a.tipo==A.JUGAR_CARTA and a.uid==pulso.uid))
        for _ in range(16):
            if g.elecciones and g.elecciones[0].clave.startswith("buscar:"):
                break
            self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
            g.aplicar(Action.no_responder())
        else:self.fail("Pulso nunca abrió Buscar")
        return g,propias,rivales,oculta

    def test_pulso_jugador_elige_nombres_distintos_y_destino_paso_a_paso(self):
        for j in (0,1):
            with self.subTest(j=j):
                g,cs,_,_=self.abrir_pulso(j)
                self.assertEqual(ses(g,1-j).observar()["tipo"],"espera")
                self.assertEqual(ses(g,j,False).observar()["tipo"],"espera")
                s=ses(g,j);o=s.observar()
                self.assertEqual(o["alcance"],"laboratorio_busqueda_propia")
                self.assertEqual(L._familia(g,o),"busqueda")
                self.assertEqual(o["eleccion"]["tipo"],"buscar_castillo_propio")
                nombres=[g.db.get(c.def_id).nombre for c in (cs[0],cs[2],cs[3])]
                opa=o
                for n in nombres:
                    o=s.observar()
                    candidato=next(c for c in o["eleccion"]["candidatas"] if c["nombre"]==n)
                    a=next(y for y in o["opciones"] if y.get("agregar")==candidato["ref"])
                    self.assertEqual(llamada(s,"elegir",o,id=a["id"])["tipo"],"aplicada")
                    if n==nombres[0]:
                        otro=s.observar()
                        self.assertFalse(any(q["nombre"]==n and q["ref"] not in otro["eleccion"]["seleccionadas"]
                                             for q in otro["eleccion"]["candidatas"]))
                        antes=instantanea(g)
                        self.assertEqual(llamada(s,"elegir",opa,id=a["id"])["codigo"],"referencia_invalida")
                        self.assertEqual(instantanea(g),antes)
                reparto=s.observar()
                self.assertEqual(reparto["eleccion"]["tipo"],"elegir_destino_busqueda")
                papel=next(c for c in reparto["eleccion"]["candidatas"] if c["nombre"]==nombres[-1])
                a=next(a for a in reparto["opciones"] if a.get("agregar")==papel["ref"])
                self.assertEqual(llamada(s,"elegir",reparto,id=a["id"])["tipo"],"aplicada")
                self.assertIs(cs[3].zona,Z.MANO)
                self.assertIs(cs[2].zona,Z.CEMENTERIO)
                self.assertEqual(sum(c.zona==Z.CEMENTERIO for c in cs[:2]),1)

    def test_busqueda_no_exporta_rival_ni_orden_y_preserva_fallo_elegible(self):
        g,propias,rivales,oculta=self.abrir_pulso(0)
        a=paquete(g,0); cadena=codificar(a)
        self.assertNotIn("Colapso Global",cadena)
        self.assertEqual(a["eleccion"]["tipo"],"buscar_castillo_propio")
        self.assertNotIn("mano",a["jugadores_visibles"][1])
        for k in ('alternativa_oculta','uid','clave','semilla_host','posicion'):
            self.assertNotIn(k,cadena)
        g.state.jugadores[0].castillo.reverse()
        g.state.jugadores[1].castillo.reverse()
        oculta.def_id=rivales[-1].def_id
        self.assertEqual(paquete(g,0),a)
        s=ses(g,0);o=s.observar()
        cierre=next(q for q in o["opciones"] if q["tipo"]=="confirmar_busqueda")
        self.assertEqual(llamada(s,"elegir",o,id=cierre["id"])["tipo"],"aplicada")
        # Pulso aún roba una después de Buscar, y Buscar baraja aun al declinar.
        # No confundir una carta robada con una carta buscada.
        publicos=g.eventos_publicos()
        self.assertFalse(any(e["tipo"]=="mover" and e.get("razon")=="buscada" for e in publicos))
        self.assertEqual(sum(e.get("n",0) for e in publicos if e["tipo"]=="robar" and e["jugador"]==0),1)
        halladas=[x for x in g.eventos_para(0) if x["tipo"]=="buscar_resuelto"]
        self.assertTrue(any(x.get("fallo_voluntario") is True for x in halladas))

    def test_una_eleccion_privada_no_concede_castillo_del_otro_asiento(self):
        g,propias,rivales,_=self.abrir_pulso(0)
        p=g.elecciones[0]
        # Mutación de la etiqueta en un fixture aislado para probar dos guardas independientes.
        p.dueno_castillo=1
        self.assertEqual(ses(g,0).observar()["tipo"],"espera")
        p.dueno_castillo=0
        p.candidatos=tuple(c.uid for c in rivales)
        self.assertEqual(ses(g,0).observar()["tipo"],"espera")

    def test_habilidad_publica_identifica_fuente_no_programa_ni_mano_rival(self):
        g=escena(0)
        g.modo_ventana_respuesta="siempre"
        numero=int(next(d.numero for d in g.db.all() if d.nombre.casefold()=="adivina szgany"))
        fuente=poner(g,0,numero,Z.MANO)
        for _ in range(4):poner(g,0,227,Z.RESERVA_ORO)
        for n in (1226,4250,2114):poner(g,0,n,Z.CASTILLO)
        for j in (0,1):
            for _ in range(6):poner(g,j,4286,Z.CASTILLO)
        oculta=poner(g,1,4052,Z.MANO)
        g.aplicar(next(a for a in g.acciones_legales() if a.tipo==A.JUGAR_CARTA and a.uid==fuente.uid))
        from myl.engine.marcos import MarcoHabilidad
        for _ in range(10):
            self.assertTrue(g.elecciones)
            e=g.elecciones[0]
            if e.tipo.value=="respuesta" and isinstance(g._marco_por_id(e.marco),MarcoHabilidad):
                break
            g.aplicar(Action.no_responder() if e.tipo.value=="respuesta" else g.acciones_legales()[0])
        else:self.fail("No apareció el MarcoHabilidad del efecto real")
        j=g.quien_decide();o=ses(g,j).observar()
        ctx=o["responde_a"]
        self.assertEqual(ctx["tipo"],"habilidad_publica")
        self.assertEqual(ctx["nombre"],g.db.get(fuente.def_id).nombre)
        self.assertTrue(ctx["texto_impreso"])
        self.assertNotIn("uid",codificar(ctx));self.assertNotIn("programa",codificar(ctx))
        g._marco_por_id(e.marco).identidad=-3499
        self.assertNotIn("responde_a",ses(g,j).observar())

if __name__=="__main__":
    unittest.main(verbosity=2)
