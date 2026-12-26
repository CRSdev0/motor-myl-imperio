import unittest
from myl.engine import ActionType as A, CardInst,Zone as Z
from myl.agentes.contrato import SesionAgente
from tests.test_contrato_agentes import llamada
from tests.plantilla_dracula import colocar_dracula as dr
from tests.plantilla_libertadores import colocar_libertadores as lt
from tools.laboratorio_ia_doble import vista_para_actor

def e_altar():
    from tests.test_lote_libertadores_79 import LoteLibertadores79
    g=LoteLibertadores79()._mixta()
    g.modo_ventana_respuesta="siempre"
    g.state.oro_de_prueba(0)
    d=next(d for d in g.db.all() if d.numero.lstrip("0")=="173" and
           g.db.ediciones[d.edicion_id]["slug"]=="ayd_vigilantes")
    c=CardInst(uid=g.state.nuevo_uid(),def_id=d.id,owner=0,controller=None,zona=Z.MANO,texto_flags=d.texto_flags)
    g.state.jugadores[0].mano.append(c)
    a=dr(g,0,1070,Z.LINEA_DEFENSA)
    b=dr(g,1,1149,Z.LINEA_DEFENSA)
    g.aplicar(next(x for x in g.acciones_legales() if x.tipo is A.JUGAR_CARTA and x.uid==c.uid))
    cerrar(g)
    return g,c,a,b

def cerrar(g):
    for _ in range(12):
        if not g.elecciones or g.elecciones[0].tipo.value!="respuesta":return
        g.aplicar(next(x for x in g.acciones_legales() if x.tipo is A.NO_RESPONDER))
    raise AssertionError("Ventana inesperada")

class TestModoAltar(unittest.TestCase):
    def test_ambos_modos_globales_visibles_y_ejecucion_ganar(self):
        for sig,delta in (("ganar_fuerza",2),("perder_fuerza",-2)):
            with self.subTest(sig=sig):
                g,c,a,b=e_altar()
                s=SesionAgente(g,0,sombra=False,laboratorio_doble=True)
                oc=s.observar()
                self.assertEqual(oc["tipo"],"decision")
                fichas=vista_para_actor(oc,1,"seleccion")["opciones"]
                self.assertEqual({x["modo"] for x in fichas},{"ganar_fuerza","perder_fuerza"})
                self.assertTrue(all("Todos los Aliados escogidos" in x["descripcion"] for x in fichas))
                objetivo=next(x for x in fichas if x["modo"]==sig)
                before=[g.fuerza_efectiva(x) for x in (a,b)]
                self.assertEqual(llamada(s,"elegir",oc,id=objetivo["id"])["tipo"],"aplicada")
                for x in (a,b):
                    p=g.elecciones[0]
                    quiere=tuple(sorted((*p.eleccion_uids,x.uid)))
                    g.aplicar(next(y for y in g.acciones_legales() if y.tipo is A.ELEGIR_CARTAS and y.uids==quiere))
                cerrar(g)
                self.assertEqual([g.fuerza_efectiva(x) for x in (a,b)],[n+delta for n in before])
