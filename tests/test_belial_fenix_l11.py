"""Belial delegates its public quantity without modifying the engine (D11)."""
import unittest

from myl.agentes.contrato import SesionAgente
from myl.engine import Action,ActionType as A,Zone as Z
from tests.test_titanes_pulso_mixto import escena,poner,aplicar,ofertas
from tests.test_destinos_y_disparos_l08 import equilibrar,info,nueva_vista_igual_con_ocultas
from tests.test_lab_compuestas_l10 import al_paso,via_id
from tests.test_disparos_laboratorio_l07 import request


class BelialCantidad(unittest.TestCase):
    def test_elegir_cero_o_uno_en_ambos_asientos_y_robar_siempre(self):
        for j in (0,1):
            for cantidad in (0,1):
                g=escena(j);equilibrar(g); f=poner(g,j,237,Z.MANO)
                v=poner(g,1-j,2103,Z.LINEA_DEFENSA)
                m=poner(g,j,227,Z.RESERVA_ORO)
                p=g.state.jugadores[j]; n=len(p.mano)-1
                aplicar(g,ofertas(g,f)[0]);e=al_paso(g,lambda q:q.clave=="hasta")
                self.assertEqual(set(a.eleccion for a in g.acciones_legales(j)),{"0","1"})
                self.assertEqual(SesionAgente(g,1-j,sombra=False,laboratorio_doble=True).observar()["tipo"],"espera")
                self.assertFalse(SesionAgente(g,j,sombra=False,laboratorio_doble=False).observar().get("opciones"))
                nueva_vista_igual_con_ocultas(g,j)
                s,d,o=via_id(g,j,lambda o,_:o.get("modo")==("belial_desterrar_una" if cantidad else "belial_no_desterrar"))
                self.assertEqual(request(s,d,id_manual=o["id"])["tipo"],"rechazada")
                if cantidad:
                    self.assertEqual(g.elecciones[0].minimo,1)
                    aplicar(g,next(a for a in g.acciones_legales(j) if a.uids==(v.uid,)))
                self.assertEqual(len(p.mano),n+1)
                self.assertEqual(v.zona,Z.DESTIERRO if cantidad else Z.LINEA_DEFENSA)
                self.assertEqual(m.zona,Z.ORO_PAGADO)

    def test_no_extender_a_otros_hasta(self):
        g=escena(0);equilibrar(g); f=poner(g,0,11,Z.MANO)
        for _ in range(10):g.state.oro_de_prueba(0)
        aplicar(g,ofertas(g,f)[0]);al_paso(g,lambda q:q.clave=="hasta")
        self.assertFalse(SesionAgente(g,0,sombra=False,laboratorio_doble=True).observar().get("opciones"))

class FenixAgencia(unittest.TestCase):
    def test_costes_reales_en_manos_cementerio_y_ambos_grupos(self):
        for j in (0,1):
            g=escena(j);equilibrar(g)
            f=poner(g,j,4066,Z.LINEA_DEFENSA)
            rec=poner(g,j,2103,Z.CEMENTERIO); mano=poner(g,j,2103,Z.MANO)
            ya=poner(g,1-j,2142,Z.LINEA_DEFENSA)
            victima=poner(g,1-j,4075,Z.LINEA_DEFENSA)
            otra=poner(g,1-j,2103,Z.LINEA_DEFENSA)
            pago=poner(g,j,227,Z.RESERVA_ORO)
            _,d,p=info(g,j)
            tipos={o.get("modo") for o in d["opciones"] if o["tipo"]=="activar_habilidad"}
            self.assertTrue({"fenix_barajar_aliado_buscar","fenix_desterrar_aliado_buscar",
                        "fenix_desterrar_mano_rival","fenix_desterrar_cementerio_rival"}<=tipos)
            nueva_vista_igual_con_ocultas(g,j)
            s,d,o=via_id(g,j,lambda o,dd:o.get("modo")=="fenix_desterrar_cementerio_rival")
            self.assertEqual(request(s,d,id_manual=o["id"])["tipo"],"rechazada")
            for _ in range(25):
                if not g.elecciones:break
                a=g.acciones_legales()
                b=next((x for x in a if x.tipo is A.NO_RESPONDER or x.uids==(victima.uid,)),None)
                aplicar(g,b or a[0])
            self.assertEqual(victima.zona,Z.DESTIERRO)
            self.assertEqual(rec.zona,Z.DESTIERRO)
            self.assertEqual(mano.zona,Z.MANO)
            self.assertEqual(pago.zona,Z.RESERVA_ORO)
            _,d,_=info(g,j)
            modos={o.get("modo") for o in d["opciones"] if o["tipo"]=="activar_habilidad"}
            self.assertNotIn("fenix_desterrar_mano_rival",modos)
            self.assertNotIn("fenix_desterrar_cementerio_rival",modos)
            self.assertIn("fenix_barajar_aliado_buscar",modos)
            self.assertIn("fenix_desterrar_aliado_buscar",modos)


class CreditoSoloPropio(unittest.TestCase):
    def test_solo_propio_sin_ids_y_expira_sin_dejar_estado_publico_incorrecto(self):
        for j in (0,1):
            g=escena(j);equilibrar(g)
            f=poner(g,j,2103,Z.MANO);g.state.oro_de_prueba(j)
            _,_,v0=info(g,j)
            g.state.generar_oro_virtual(1-j,5)
            _,_,v1=info(g,j)
            self.assertNotIn("oro_virtual_propio",v0)
            self.assertNotIn("oro_virtual_propio",v1)
            g.state.generar_oro_virtual(j,1,restriccion={"accion":"jugar_carta","tipos":["Aliados","Armas"]})
            _,d,v2=info(g,j)
            expected=[{"cantidad":1,"uso":{"accion":"jugar_carta","tipos":["Aliados","Armas"]},"vence":"fin_turno"}]
            self.assertEqual(d["oro_virtual_propio"],expected)
            self.assertEqual(v2["oro_virtual_propio"],expected)
            self.assertEqual(SesionAgente(g,1-j,sombra=False,laboratorio_doble=True).observar()["tipo"],"espera")
            nueva_vista_igual_con_ocultas(g,j)
            g.state.limpiar_oro_virtual()
            _,d,_=info(g,j)
            self.assertNotIn("oro_virtual_propio",d)
            self.assertEqual(f.zona,Z.MANO)


if __name__=="__main__":unittest.main()
