"""Controles de datos públicos visibles, sin cambiar reglas ni exponer ocultas."""
import unittest
from myl.engine import Action, ActionType as A, CardInst, TP, Zone as Z
from myl.agentes.contrato import SesionAgente
from myl.agentes.perfil_sombra import impresion
from tests.plantilla_dracula import colocar_dracula as dr
from tests.plantilla_libertadores import colocar_libertadores as lt
from tools.laboratorio_ia_doble import _familia,vista_para_actor

def mixta():
    from tests.test_lote_libertadores_79 import LoteLibertadores79
    g=LoteLibertadores79()._mixta()
    g.modo_ventana_respuesta="siempre"
    return g

def alas(g,owner,portador):
    d=next(d for d in g.db.all() if d.numero.lstrip("0")=="171"
           and (g.db.ediciones.get(d.edicion_id) or {}).get("slug")=="ayd_vigilantes")
    c=CardInst(uid=g.state.nuevo_uid(),def_id=d.id,owner=owner,
               controller=portador.controller,zona=Z.LINEA_APOYO,texto_flags=d.texto_flags)
    g.state.jugadores[portador.controller].linea_apoyo.append(c)
    portador.armas.append(c.uid)
    return c

def mirar(g):
    j=g.quien_decide()
    o=SesionAgente(g,j,sombra=False,laboratorio_doble=True).observar()
    return vista_para_actor(o,1,_familia(g,o) or "otra")

def ficha(pack,nombre,ron=0):
    canon=" ".join(nombre.casefold().split())
    return [d for p in pack["jugadores_visibles"] for d in p["mesa"]+p.get("mano",[])
            if " ".join(d["nombre"].casefold().split())==canon][ron]

class TestContextoMesaLAB(unittest.TestCase):
    def test_arma_en_aliado_ajeno_y_palabras_impresas_vs_vigentes(self):
        g=mixta()
        port=dr(g,0,1190,Z.LINEA_DEFENSA)
        arma=alas(g,1,port)
        dr(g,0,1190,Z.MANO)
        p=mirar(g);d=ficha(p,"dracu");ar=ficha(p,"alas de angel")
        self.assertEqual(ar["portador"],d["ref"])
        self.assertEqual(d["armas"],[ar["ref"]])
        self.assertEqual((ar["dueno"],ar["controlador"]),(1,0))
        self.assertIn("Furia",d["palabras_clave_impresas"])
        self.assertIn("Furia",d["palabras_de_combate_vigentes"])
        self.assertIn("Imbloqueable",d["palabras_de_combate_vigentes"])
        lt(g,1,2222,Z.LINEA_APOYO)
        d=ficha(mirar(g),"dracu")
        self.assertIn("Furia",d["palabras_clave_impresas"])
        self.assertNotIn("Furia",d["palabras_de_combate_vigentes"])
        self.assertIn("Imbloqueable",d["palabras_de_combate_vigentes"])

    def test_mismo_documento_tras_permutar_ocultas_del_rival(self):
        g=mixta();c=dr(g,0,1190,Z.LINEA_DEFENSA);alas(g,1,c)
        a=dr(g,1,1149,Z.MANO);b=dr(g,1,1129,Z.CASTILLO)
        def sin_tokens(p):
            return {**p,"opciones":[{k:v for k,v in x.items() if k!="id"} for x in p["opciones"]]}
        p=mirar(g)
        r=g.state.jugadores[1]
        i,j=r.mano.index(a),r.castillo.index(b)
        r.mano[i],r.castillo[j]=b,a
        a.zona,b.zona=Z.CASTILLO,Z.MANO
        q=mirar(g)
        self.assertFalse(any("mano" in asiento for asiento in q["jugadores_visibles"] if asiento["asiento"]==1))
        self.assertEqual(sin_tokens(p),sin_tokens(q))
        self.assertIn("portador",ficha(q,"alas de angel"))

    def test_tamales_fase_final_publica(self):
        g=mixta()
        g.state.turno=2
        g.state.turno_de=g.state.activo=1
        g.state.inactivo=0
        g.state.prioridad=1
        dr(g,1,1229,Z.ORO_PAGADO)
        dr(g,1,1149,Z.CEMENTERIO)
        dr(g,1,1232,Z.MANO)
        g.state.tp=TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        self.assertTrue(g.elecciones)
        decl=g.elecciones[0]
        self.assertEqual(decl.parametro,"declaracion_disparadores")
        token,=[k for k,t in decl.candidatos_etiquetas.items() if "fase_final:tamales_baraja_tres_cementerios" in t]
        acto,=[a for a in g.acciones_legales(1) if a.tipo is A.ELEGIR_CARTAS and a.uids==(token,)]
        g.aplicar(acto)
        # Los objetivos se declaran en el Paso A, antes de la ventana de respuesta.
        objetivos=g.elecciones[0]
        self.assertTrue(objetivos.clave.endswith(":tamales_cementerios"),objetivos.clave)
        g.aplicar(Action.elegir_cartas(objetivos.candidatos[:1]))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.value,"respuesta",g.elecciones[0].clave)
        p=mirar(g)
        co=p["responde_a"]
        self.assertEqual(co["motivo_publico"],"fase_final")
        self.assertEqual(co["numero"].lstrip("0"),"1229")
        self.assertEqual(co["fuente"],ficha(p,"tamales")["ref"])
        self.assertIn("no_responder",{o["tipo"] for o in p["opciones"]})
