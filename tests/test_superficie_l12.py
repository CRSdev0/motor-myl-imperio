import unittest
from myl.agentes.contrato import SesionAgente
from myl.engine import Action,ActionType as A,TP,Zone as Z
from tests.test_titanes_pulso_mixto import escena,poner,aplicar,ofertas
from tests.test_destinos_y_disparos_l08 import equilibrar,info,nueva_vista_igual_con_ocultas
from tests.test_lab_compuestas_l10 import via_id
from tests.test_disparos_laboratorio_l07 import request

class FuerzaImpresion(unittest.TestCase):
    def test_mano_propia_impresa_y_mesa_efectiva_no_se_mezclan(self):
        for j in (0,1):
            g=escena(j);equilibrar(g);g.state.oro_de_prueba(j)
            p=poner(g,j,4009,Z.MANO);arma=poner(g,j,1013,Z.MANO)
            bien=poner(g,j,4067,Z.LINEA_DEFENSA)
            def m(pa,ref,lista):return next(x for x in pa if str(x.get("numero","")).lstrip("0")==ref and x.get("zona")==lista)
            z=SesionAgente(g,j,sombra=False,laboratorio_doble=True).observar()
            own=z["vista"]["jugadores"][j];riv=z["vista"]["jugadores"][1-j]
            self.assertNotIn("mano",riv)
            r=m(own["mano"],"4009","Mano")
            self.assertEqual(r["fuerza_impresa"],g.db.get(p.def_id).fuerza)
            self.assertNotIn("fuerza",r)
            self.assertNotIn("fuerza_impresa",m(own["mano"],"1013","Mano"))
            self.assertIn("fuerza",m(own["mesa_y_zonas"],"4067","Línea de Defensa"))
            self.assertNotIn("fuerza_impresa",m(own["mesa_y_zonas"],"4067","Línea de Defensa"))
            vieja=SesionAgente(g,j,sombra=True,laboratorio_doble=False).observar()
            self.assertNotIn("fuerza_impresa",m(vieja["vista"]["jugadores"][j]["mano"],"4009","Mano"))
            nueva_vista_igual_con_ocultas(g,j)

class NeiraRamas(unittest.TestCase):
    def abrir(self,j,segundo):
        g=escena(j);equilibrar(g)
        n=poner(g,j,2061,Z.LINEA_DEFENSA)
        if segundo:poner(g,j,2103,Z.LINEA_DEFENSA)
        rival=poner(g,1-j,4075,Z.CEMENTERIO)
        oro=poner(g,1-j,3378,Z.CEMENTERIO)
        g.state.tp=TP.DECLARAR_ATAQUE
        aplicar(g,Action.atacar((n.uid,)))
        for _ in range(36):
            if not g.elecciones:g.auto_avanzar()
            if g.elecciones and (g.elecciones[0].clave=="bandido_neira_modo" or
                                 not segundo and g.elecciones[0].tipo.value=="cartas"):
                return g,n,rival,oro
            a=next((x for x in g.acciones_legales() if x.tipo in (A.NO_RESPONDER,A.PASAR_PRIORIDAD)
                   or (x.tipo is A.DECLARAR_BLOQUEO and not x.pares)),None)
            assert a is not None,(g.state.tp.name,g.elecciones[0].clave if g.elecciones else None)
            aplicar(g,a)
        raise AssertionError("No hay rama de Neira")
    def test_opciones_y_resolucion_en_ambos_asientos(self):
        for j in (0,1):
            for modo in ("neira_desterrar_hasta_dos","neira_oro_sin_habilidad"):
                g,n,rival,oro=self.abrir(j,True)
                self.assertEqual(n.zona,Z.LINEA_ATAQUE)
                self.assertEqual(SesionAgente(g,1-j,sombra=False,laboratorio_doble=True).observar()["tipo"],"espera")
                nueva_vista_igual_con_ocultas(g,j)
                s,d,o=via_id(g,j,lambda o,_:o.get("modo")==modo)
                self.assertEqual(request(s,d,id_manual=o["id"])["tipo"],"rechazada")
                for _ in range(28):
                    if not g.elecciones:break
                    acc=g.acciones_legales()
                    u=rival.uid if modo=="neira_desterrar_hasta_dos" else oro.uid
                    a=next((a for a in acc if a.tipo is A.NO_RESPONDER or a.uids==(u,)),None)
                    aplicar(g,a or acc[0])
                if modo=="neira_oro_sin_habilidad":
                    self.assertEqual(oro.zona,Z.ORO_PAGADO)
                    self.assertEqual(oro.owner,1-j)
                    self.assertEqual(oro.jugador_de_juego,j)
                else:self.assertEqual(rival.zona,Z.DESTIERRO)
    def test_solo_neira_no_ofrece_modalidad_oro(self):
        for j in (0,1):
            g,n,r,o=self.abrir(j,False)
            self.assertTrue(all(a.tipo is not A.ELEGIR_OPCION for a in g.acciones_legales()))
            self.assertEqual(o.zona,Z.CEMENTERIO)
